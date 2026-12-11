# Routing evaluation

Synthetic data: 500 labelled requests (`data/requests.csv`), 51 active rules (`data/routing_rules.csv`). Reproduce with `python data/evaluate_routing.py --requests data/requests.csv --rules data/routing_rules.csv --out results/routing_v2_dev.md`.

| metric | value |
|---|---|
| category accuracy | 499/500 = 99.8% |
| priority accuracy | 491/500 = 98.2% |
| category and priority both right | 490/500 = 98.0% |
| High-priority requests flagged High | 85/94 = 90.4% |

## Category confusion table

| true \ predicted | Price check | Order change | Missing documents | Billing | Delivery status | Other | recall |
|---|---|---|---|---|---|---|---|
| **Price check** | 119 | 0 | 0 | 0 | 0 | 0 | 100% |
| **Order change** | 0 | 101 | 0 | 0 | 0 | 1 | 99% |
| **Missing documents** | 0 | 0 | 71 | 0 | 0 | 0 | 100% |
| **Billing** | 0 | 0 | 0 | 70 | 0 | 0 | 100% |
| **Delivery status** | 0 | 0 | 0 | 0 | 106 | 0 | 100% |
| **Other** | 0 | 0 | 0 | 0 | 0 | 32 | 100% |
| precision | 100% | 100% | 100% | 100% | 100% | 97% | |


## Priority confusion table

| true \ predicted | High | Medium | Low | recall |
|---|---|---|---|---|
| **High** | 85 | 9 | 0 | 90% |
| **Medium** | 0 | 325 | 0 | 100% |
| **Low** | 0 | 0 | 81 | 100% |
| precision | 100% | 97% | 100% | |


## Misrouted requests (10)

| id | subject | body (first line) | true | predicted |
|---|---|---|---|---|
| REQ-0087 | Packing list missing | Shipment for SO-42969 arrived without a packing list. Our line is down. | Missing documents / High | Missing documents / Medium |
| REQ-0142 | Cost of hydraulic hose DN12 | How much does hydraulic hose DN12 cost per unit at 500 pcs? Our line is down. | Price check / High | Price check / Medium |
| REQ-0145 | Has SO-43769 shipped? | Has order SO-43769 shipped yet? Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0179 | Price request sensor module S-40 | Hello, can you send me your current price for 1000 pcs of sensor module S-40? Thanks Our line is down. | Price check / High | Price check / Medium |
| REQ-0201 | Order SO-41363 not arrived | Order SO-41363 has not arrived at our site. Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0279 | New deilvery address for SO-43389 | Please update the delivery address for order SO-43389 to our warehouse in Halle. Our line is down. | Order change / High | Order change / Medium |
| REQ-0288 | Order SO-41419 - quantity | Could you cahnge the quantity on order SO-41419 to 250 pcs? | Order change / Medium | Other / Medium |
| REQ-0314 | Certificate missing SO-47381 | The material certificate for hydraulic hose DN12 on order SO-47381 was not in the shipment. Our line is down. | Missing documents / High | Missing documents / Medium |
| REQ-0369 | Has SO-44444 shipped? | Has order SO-44444 shipped yet? Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0372 | Cancel line 2 of SO-43706 | We need to cancel line 2 (cable gland PG9) on order SO-43706. Our line is down. | Order change / High | Order change / Medium |
