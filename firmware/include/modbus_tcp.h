#pragma once
#include <Arduino.h>
#include <WiFi.h>
// Cliente deliberadamente limitado a FC03 y FC16. No reintenta escrituras.
class ModbusTcp {
 public:
  bool readHolding(IPAddress ip, uint16_t port, uint8_t unit, uint16_t start, uint16_t count, uint16_t* out);
  bool writeHolding(IPAddress ip, uint16_t port, uint8_t unit, uint16_t start, uint16_t count, const uint16_t* values);
  uint8_t exceptionCode() const { return exception_; }
 private:
  uint16_t tx_=0;
  uint8_t exception_=0;
  bool exchange(IPAddress ip, uint16_t port, uint8_t unit, const uint8_t* pdu, size_t n, uint8_t* reply, size_t& len);
};
