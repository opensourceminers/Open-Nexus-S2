// SPDX-License-Identifier: GPL-3.0-only
// Open Nexus S2 R1 fixture. No ASIC startup, power commands, saved settings or network stack.
#include <stdio.h>
#include <string.h>
#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "driver/spi_master.h"
#include "esp_check.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static i2c_master_bus_handle_t bus;
static spi_device_handle_t lan;
static i2c_master_dev_handle_t asic_temp, vr_temp, fan, vrm;

static i2c_master_dev_handle_t attach(uint8_t address)
{
    i2c_master_dev_handle_t dev;
    i2c_device_config_t cfg = {
        .dev_addr_length = I2C_ADDR_BIT_LEN_7, .device_address = address,
        .scl_speed_hz = 100000,
    };
    ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &cfg, &dev));
    return dev;
}

static bool read_bytes(i2c_master_dev_handle_t dev, uint8_t reg, uint8_t *buf, size_t count)
{
    return i2c_master_transmit_receive(dev, &reg, 1, buf, count, 100) == ESP_OK;
}

static void temperature(i2c_master_dev_handle_t dev, const char *name)
{
    uint8_t bytes[2];
    if (!read_bytes(dev, 0, bytes, 2)) {
        printf(" %s=NA", name);
        return;
    }
    const int16_t raw = (int16_t)(((uint16_t)bytes[0] << 8) | bytes[1]);
    printf(" %s=%.2fC", name, (double)raw / 256.0);
}

static void fan_status(void)
{
    uint8_t id, hi, lo;
    if (!read_bytes(fan, 0xfd, &id, 1) || id != 0x36) {
        printf(" EMC2302=NA");
        return;
    }
    printf(" EMC2302=36");
    if (read_bytes(fan, 0x4e, &hi, 1) && read_bytes(fan, 0x4f, &lo, 1)) {
        unsigned count = ((unsigned)hi << 5) | (lo >> 3);
        printf(" M2_TACH_RAW=%u%s", count, (!count || count >= 8191) ? "_INVALID" : "");
    } else {
        printf(" M2_TACH_RAW=NA");
    }
}

static void power_status(void)
{
    static const uint8_t expected[] = {6, 0x54, 0x49, 0x54, 0x6d, 0x24, 0x41};
    uint8_t id[sizeof(expected)], op, cfg, mode, v[2];
    if (!read_bytes(vrm, 0xad, id, sizeof(id))) {
        printf(" VRM=NA");
        return;
    }
    if (memcmp(id, expected, sizeof(id))) {
        printf(" VRM=ID_MISMATCH");
        return;
    }
    printf(" VRM=TPS546D24A");
    if (!read_bytes(vrm, 0x01, &op, 1) || !read_bytes(vrm, 0x02, &cfg, 1) ||
        !read_bytes(vrm, 0x20, &mode, 1) || !read_bytes(vrm, 0x8b, v, 2)) {
        printf(" PMBUS=READ_ERROR");
        return;
    }
    printf(" OP=%02X CFG=%02X MODE=%02X VOUT_RAW=%04X", op, cfg, mode,
           ((unsigned)v[1] << 8) | v[0]);
    if (op != 0) printf(" CHECK_OPERATION");
}

static int lan_reg(uint8_t offset)
{
    // W5500, block 0, read in variable length mode.
    spi_transaction_t t = {.flags = SPI_TRANS_USE_TXDATA | SPI_TRANS_USE_RXDATA, .length = 32};
    t.tx_data[1] = offset;
    return spi_device_transmit(lan, &t) == ESP_OK ? (int)t.rx_data[3] : -1;
}

void app_main(void)
{
    // ASIC reset asserted and both LDOs disabled. External inhibition still required.
    ESP_ERROR_CHECK(gpio_set_level(GPIO_NUM_1, 0));
    ESP_ERROR_CHECK(gpio_set_level(GPIO_NUM_21, 0));
    gpio_config_t inhibit = {.pin_bit_mask = (1ULL << 1) | (1ULL << 21), .mode = GPIO_MODE_OUTPUT};
    ESP_ERROR_CHECK(gpio_config(&inhibit));
    i2c_master_bus_config_t cfg = {
        .i2c_port = I2C_NUM_0, .sda_io_num = GPIO_NUM_44, .scl_io_num = GPIO_NUM_43,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7,
    };
    ESP_ERROR_CHECK(i2c_new_master_bus(&cfg, &bus));
    asic_temp = attach(0x48);
    vr_temp = attach(0x49);
    fan = attach(0x2e);
    vrm = attach(0x24);
    spi_bus_config_t spi = {
        .mosi_io_num = 11, .miso_io_num = 13, .sclk_io_num = 12,
        .quadwp_io_num = -1, .quadhd_io_num = -1,
    };
    spi_device_interface_config_t chip = {.clock_speed_hz = 1000000, .mode = 0,
                                         .spics_io_num = 10, .queue_size = 1};
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &spi, SPI_DMA_DISABLED));
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &chip, &lan));
    for (unsigned i=0;;++i) {
        vTaskDelay(pdMS_TO_TICKS(2000));
        printf("S2_DIAG %u RESET_CMD=0 LDO_CMD=0", i);
        temperature(asic_temp, "U37");
        temperature(vr_temp, "U38");
        fan_status();
        power_status();
        int version = lan_reg(0x39);
        int phy = version == 4 ? lan_reg(0x2e) : -1;
        printf(" W5500_VERSION=%d LINK=%d\n", version, phy < 0 ? -1 : (phy & 1));
        fflush(stdout);
    }
}
