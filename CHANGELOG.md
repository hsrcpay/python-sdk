# Changelog

## [1.0.0-rc.5](https://github.com/hsrcpay/python-sdk/compare/v1.0.0-rc.4...v1.0.0-rc.5) (2026-12-30)


### Features

* unknown outcomes, longer payment timeouts and the current API ([#13](https://github.com/hsrcpay/python-sdk/issues/13)) ([fa11d85](https://github.com/hsrcpay/python-sdk/commit/fa11d8578fa8a0d68eeddabffb9855999d058125))

## [1.0.0-rc.4](https://github.com/hsrcpay/python-sdk/compare/v1.0.0-rc.3...v1.0.0-rc.4) (2026-12-28)


### ⚠ BREAKING CHANGES

* the actor type of a connector is CONNECTOR ([#10](https://github.com/hsrcpay/python-sdk/issues/10))

### Features

* the actor type of a connector is CONNECTOR ([#10](https://github.com/hsrcpay/python-sdk/issues/10)) ([36c0c4c](https://github.com/hsrcpay/python-sdk/commit/36c0c4c83224fe1ca5fe354292a0eb3d5e12ad18))

## [1.0.0-rc.3](https://github.com/hsrcpay/python-sdk/compare/v1.0.0-rc.2...v1.0.0-rc.3) (2026-12-26)


### ⚠ BREAKING CHANGES

* (1) amounts on checkout_sessions.update_amount, customer credits, pending invoice items and invoice lines are integers in minor units, not text; (2) payment link amounts are strings of digits, such as "2900"; (3) include_stats and include_archived are booleans; (4) guest and has_active_subscription take only "true" or "false"; (5) a query flag set to False is sent as false, leave it out to send nothing; (6) address, city, state and zip are gone from customers.update, use customers.addresses; (7) billing_cycle_anchor, period_start and period_end are ISO 8601 text with Z or a UTC offset; (8) preferences.card has its own type on payments.confirm, with a required authentication; (9) the type RetrievePaymentProviderParamsSandboxMode is now BooleanText; (10) account.update returns AccountUpdateResult, without the requirement fields.

### Features

* follow the current API, with account requirements and card lookup ([#8](https://github.com/hsrcpay/python-sdk/issues/8)) ([46c983f](https://github.com/hsrcpay/python-sdk/commit/46c983f8c489a5f56c4939703bce67cdb2f1cd5d))
* regenerate from the HSRCPay API 2026-12-19 ([8d94cee](https://github.com/hsrcpay/python-sdk/commit/8d94cee942dd9b3d851a28161fa0eccb0d9b923d))
* regenerate from the HSRCPay API 2026-12-19 ([3479515](https://github.com/hsrcpay/python-sdk/commit/34795158ff40f55e71e1136aa4c2d0ce0ac9d19c))

## [1.0.0-rc.2](https://github.com/hsrcpay/python-sdk/compare/v1.0.0-rc.1...v1.0.0-rc.2) (2026-12-22)


### ⚠ BREAKING CHANGES

* names and signatures change. UPGRADING.md lists each one.

### Features

* generate the SDK from the OpenAPI document with sdkgen ([#2](https://github.com/hsrcpay/python-sdk/issues/2)) ([47f50fe](https://github.com/hsrcpay/python-sdk/commit/47f50fe36f0f0b316f9875ded33bfc682b2ba3d9))

## [1.0.0-rc.1](https://github.com/hsrcpay/python-sdk/compare/v0.1.0...v1.0.0-rc.1) (2026-12-11)


### Features

* full API coverage, mirroring the Node SDK ([f232be9](https://github.com/hsrcpay/python-sdk/commit/f232be96fa860e1264597f03c77e95e859a95a0d))
* initial Python SDK ([7f6fb61](https://github.com/hsrcpay/python-sdk/commit/7f6fb612e49f10096db37367aec5a71e5f3b4fb5))

## Changelog
