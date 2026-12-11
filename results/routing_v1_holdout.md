# Routing evaluation

Synthetic data: 500 labelled requests (`data/requests_holdout.csv`), 36 active rules (`data/routing_rules_v1.csv`). Reproduce with `python data/evaluate_routing.py --requests data/requests_holdout.csv --rules data/routing_rules_v1.csv --out results/routing_v1_holdout.md`.

| metric | value |
|---|---|
| category accuracy | 282/500 = 56.4% |
| priority accuracy | 405/500 = 81.0% |
| category and priority both right | 225/500 = 45.0% |
| High-priority requests flagged High | 48/85 = 56.5% |

## Category confusion table

| true \ predicted | Price check | Order change | Missing documents | Billing | Delivery status | Other | recall |
|---|---|---|---|---|---|---|---|
| **Price check** | 83 | 0 | 0 | 0 | 0 | 25 | 77% |
| **Order change** | 0 | 24 | 0 | 0 | 0 | 96 | 20% |
| **Missing documents** | 0 | 0 | 61 | 0 | 0 | 18 | 77% |
| **Billing** | 0 | 0 | 0 | 40 | 0 | 20 | 67% |
| **Delivery status** | 0 | 0 | 0 | 0 | 38 | 59 | 39% |
| **Other** | 0 | 0 | 0 | 0 | 0 | 36 | 100% |
| precision | 100% | 100% | 100% | 100% | 100% | 14% | |


## Priority confusion table

| true \ predicted | High | Medium | Low | recall |
|---|---|---|---|---|
| **High** | 48 | 37 | 0 | 56% |
| **Medium** | 0 | 329 | 0 | 100% |
| **Low** | 0 | 58 | 28 | 33% |
| precision | 100% | 78% | 100% | |


## Misrouted requests (275)

| id | subject | body (first line) | true | predicted |
|---|---|---|---|---|
| REQ-0001 | Track and trace SO-49638 | Please share the tracking link for SO-49638. Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0004 | Prices for control relay CR-24 | Could you tell us what 100 pieces of control relay CR-24 would cost us? The truck leaves at 2pm, we need an answer before that. | Price check / High | Price check / Medium |
| REQ-0005 | Credit for return SO-42748 | When will we get the credit note for the returned bearing 6204-2RS? Just for our records. | Billing / Low | Billing / Medium |
| REQ-0006 | No delivery note in box | The parcel for SO-48991 came without any delivery note. Not time critical. | Missing documents / Low | Missing documents / Medium |
| REQ-0007 | Status of SO-49979 | Can you give me the status of delivery for SO-49979? | Delivery status / Medium | Other / Medium |
| REQ-0009 | Modify SO-45360 | Can you modify SO-45360 so that pallet wrap 23my ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0010 | SO-49574 quantity correction | Small correction for SO-49574: we need 500 pcs, not the amount in the PO. Whenever it suits you. | Order change / Low | Other / Medium |
| REQ-0011 | Shipping date SO-40508 | When does SO-40508 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0012 | Shipping date SO-47397 | When does SO-47397 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0015 | SO-40300 still not here | We are still waiting for SO-40300, it has not arrived. Not time critical. | Delivery status / Low | Delivery status / Medium |
| REQ-0016 | Prcies for gasket kit GK-7 | Could you tell us what 100 pieces of gasket kit GK-7 would cost us? Whenever it suits you. | Price check / Low | Other / Medium |
| REQ-0020 | Modify SO-42505 | Can you modify SO-42505 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0026 | Change of bank details | Please note our new company address from 1 January. Low priority. | Other / Low | Other / Medium |
| REQ-0028 | Track and trace SO-45587 | Please share the trakcing link for SO-45587. | Delivery status / Medium | Other / Medium |
| REQ-0030 | Update to our order SO-48942 | We have to reduce cable gland PG9 on order SO-48942 to 100 pcs. Low priority. | Order change / Low | Other / Medium |
| REQ-0034 | Duplicate charge SO-41564 | We were billed twice for order SO-41564. The truck leaves at 2pm, we need an answer before that. | Billing / High | Other / Medium |
| REQ-0035 | SO-45333 quantity correction | Small correction for SO-45333: we need 250 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0037 | Status of SO-48601 | Can you give me the status of delivery for SO-48601? | Delivery status / Medium | Other / Medium |
| REQ-0039 | Shipping date SO-40262 | When does SO-40262 leave your warehouse? Low priority. | Delivery status / Low | Other / Medium |
| REQ-0040 | Duplicate charge SO-46448 | We were billed twice for order SO-46448. Just for our records. | Billing / Low | Other / Medium |
| REQ-0041 | Status of SO-41193 | Can you give me the status of delivery for SO-41193? | Delivery status / Medium | Other / Medium |
| REQ-0042 | Duplicate charge SO-49458 | We were billed twice for order SO-49458. | Billing / Medium | Other / Medium |
| REQ-0043 | Modify SO-45824 | Can you modify SO-45824 so that control relay CR-24 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0044 | Change of bank details | Please note our new company address from 1 January. Low priority. | Other / Low | Other / Medium |
| REQ-0045 | Documents for customs SO-47006 | Customs is holding SO-47006, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0046 | Shipping date SO-42350 | When does SO-42350 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0047 | SO-43580 quantity correction | Small correction for SO-43580: we need 1000 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0048 | SO-42609 quantity correction | Small correction for SO-42609: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0050 | Update to our order SO-44231 | We have to reduce gasket kit GK-7 on order SO-44231 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0052 | Please cancel SO-46583 | Please cancel order SO-46583 completely, the project was stopped. Production stops tomorrow morning without it. | Order change / High | Order change / Medium |
| REQ-0053 | SO-46261 quantity correction | Small correction for SO-46261: we need 500 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0054 | Duplicate charge SO-47316 | We were billed twice for order SO-47316. | Billing / Medium | Other / Medium |
| REQ-0057 | SO-41242 qunatity correction | Small correction for SO-41242: we need 1000 pcs, not the amount in the PO. Low priority. | Order change / Low | Other / Medium |
| REQ-0060 | Update to our order SO-43538 | We have to reduce sensor module S-40 on order SO-43538 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0065 | No delivery note in box | The parcel for SO-42774 came without any delivery note. Just for our records. | Missing documents / Low | Missing documents / Medium |
| REQ-0066 | Shipping date SO-45652 | When does SO-45652 leave your warehouse? Critical for a shipment tonight. | Delivery status / High | Other / Medium |
| REQ-0068 | Update to our order SO-48318 | We have to reduce hydraulic hose DN12 on order SO-48318 to 50 pcs. | Order change / Medium | Other / Medium |
| REQ-0069 | Shipping date SO-42435 | When does SO-42435 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0070 | Update to our order SO-45281 | We have to reduce gasket kit GK-7 on order SO-45281 to 20 pcs. No rush at all. | Order change / Low | Other / Low |
| REQ-0072 | Request for quotation | We kindly ask for your best offer on 500 x bearing 6204-2RS. | Price check / Medium | Other / Medium |
| REQ-0074 | Documents for customs SO-40136 | Customs is holding SO-40136, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0075 | Question about invoice SO-48024 | The VAT on your invoice for SO-48024 looks wrong. Low priority. | Billing / Low | Billing / Medium |
| REQ-0076 | Modify SO-42011 | Can you modify SO-42011 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0077 | Shipping date SO-48804 | When does SO-48804 leave your warehouse? Production is blocked. | Delivery status / High | Other / High |
| REQ-0080 | Status of SO-49753 | Can you give me the status of delivery for SO-49753? Production is blocked. | Delivery status / High | Other / High |
| REQ-0081 | Credit for return SO-49285 | When will we get the credit note for the returned bearing 6204-2RS? Critical for a shipment tonight. | Billing / High | Billing / Medium |
| REQ-0082 | SO-42308 quantity correction | Small correction for SO-42308: we need 20 pcs, not the amount in the PO. Whenever it suits you. | Order change / Low | Other / Medium |
| REQ-0083 | Payment terms | Can we switch to 60 days payment terms? Our customer threatens a penalty if this is late. | Billing / High | Billing / Medium |
| REQ-0084 | Request for quotation | We kindly ask for your best offer on 20 x pallet wrap 23my. | Price check / Medium | Other / Medium |
| REQ-0085 | Modify SO-47853 | Can you modify SO-47853 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0086 | Modify SO-40828 | Can you modify SO-40828 so that hydraulic hose DN12 ships in two parts? Production is blocked. | Order change / High | Other / High |
| REQ-0088 | Status of SO-42370 | Can you give me the status of delivery for SO-42370? Production is blocked. | Delivery status / High | Other / High |
| REQ-0089 | Shipping date SO-44596 | When does SO-44596 leave your warehouse? No rush at all. | Delivery status / Low | Other / Low |
| REQ-0091 | Shipping date SO-44689 | When does SO-44689 leave your warehouse? Very urgent! | Delivery status / High | Other / High |
| REQ-0093 | Modify SO-40944 | Can you modify SO-40944 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0095 | SO-43929 quantity correction | Small correction for SO-43929: we need 500 pcs, not the amount in the PO. Our customer is waiting for this. | Order change / High | Other / High |
| REQ-0096 | Status of SO-46245 | Can you give me the status of delivery for SO-46245? | Delivery status / Medium | Other / Medium |
| REQ-0097 | Duplicate charge SO-43168 | We were billed twice for order SO-43168. | Billing / Medium | Other / Medium |
| REQ-0100 | SO-44148 quantity correction | Small correction for SO-44148: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0101 | SO-41884 quantity correction | Small correction for SO-41884: we need 20 pcs, not the amount in the PO. No rush at all. | Order change / Low | Other / Low |
| REQ-0102 | Duplicate charge SO-41894 | We were billed twice for order SO-41894. Whenever it suits you. | Billing / Low | Other / Medium |
| REQ-0103 | Request for quotation | We kindly ask for your best offer on 250 x sensor module S-40. Production is blocked. | Price check / High | Other / High |
| REQ-0105 | Modify SO-49387 | Can you modify SO-49387 so that pallet wrap 23my ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0107 | Status of SO-43069 | Can you give me the status of delivery for SO-43069? | Delivery status / Medium | Other / Medium |
| REQ-0108 | Request for quotation | We kindly ask for your best offer on 250 x cable gland PG9. | Price check / Medium | Other / Medium |
| REQ-0109 | Modify SO-43800 | Can you modify SO-43800 so that control relay CR-24 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0110 | SO-40243 still not here | We are still waiting for SO-40243, it has not arrived. Low priority. | Delivery status / Low | Delivery status / Medium |
| REQ-0111 | Modify SO-49935 | Can you modify SO-49935 so that M8 hex bolts ships in two parts? Whenever it suits you. | Order change / Low | Other / Medium |
| REQ-0113 | Request for quotation | We kindly ask for your best offer on 1000 x bearing 6204-2RS. | Price check / Medium | Other / Medium |
| REQ-0115 | Modify SO-47315 | Can you modify SO-47315 so that sensor module S-40 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0117 | Shipping date SO-43248 | When does SO-43248 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0118 | Documents for customs SO-42749 | Customs is holding SO-42749, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0121 | Payment terms | Can we switch to 60 days payment terms? Our customer threatens a penalty if this is late. | Billing / High | Billing / Medium |
| REQ-0122 | SO-49596 quanitty correction | Small correction for SO-49596: we need 20 pcs, not the amount in the PO. Our customer is waiting for this. | Order change / High | Other / High |
| REQ-0123 | Duplicate charge SO-45027 | We were billed twice for order SO-45027. | Billing / Medium | Other / Medium |
| REQ-0125 | Status of SO-48428 | Can you give me the status of delivery for SO-48428? | Delivery status / Medium | Other / Medium |
| REQ-0126 | Request for quotation | We kindly ask for your best offer on 100 x hydraulic hose DN12. | Price check / Medium | Other / Medium |
| REQ-0128 | Track and trace SO-45799 | Please share the tarcking link for SO-45799. Not time critical. | Delivery status / Low | Other / Medium |
| REQ-0129 | Update to our order SO-40576 | We have to reduce sensor module S-40 on order SO-40576 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0130 | Modify SO-45803 | Can you modify SO-45803 so that M8 hex bolts ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0133 | Question about invoice SO-43440 | The VAT on your invoice for SO-43440 looks wrong. We need this within the hour. | Billing / High | Billing / Medium |
| REQ-0134 | Modify SO-49455 | Can you modify SO-49455 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0135 | Track and trace SO-42857 | Please share the trakcing link for SO-42857. Just for our records. | Delivery status / Low | Other / Medium |
| REQ-0136 | Duplicate charge SO-46161 | We were billed twice for order SO-46161. | Billing / Medium | Other / Medium |
| REQ-0140 | Status of SO-45450 | Can you give me the status of delievry for SO-45450? Low priority. | Delivery status / Low | Other / Medium |
| REQ-0146 | SO-49614 quantity correction | Small correction for SO-49614: we need 20 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0148 | Request for quotation | We kindly ask for your best offer on 250 x pallet wrap 23my. | Price check / Medium | Other / Medium |
| REQ-0150 | Status of SO-40565 | Can you give me the status of delivery for SO-40565? Critical for a shipment tonight. | Delivery status / High | Other / Medium |
| REQ-0152 | Duplicate charge SO-43393 | We were billed twice for order SO-43393. | Billing / Medium | Other / Medium |
| REQ-0153 | Request for quotation | We kindly ask for your best offer on 100 x M8 hex bolts. We need this within the hour. | Price check / High | Other / Medium |
| REQ-0154 | Duplicate charge SO-43076 | We were billed twice for order SO-43076. | Billing / Medium | Other / Medium |
| REQ-0155 | SO-45528 quantity correction | Small correction for SO-45528: we need 100 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0156 | Documents for customs SO-49577 | Customs is holding SO-49577, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0157 | Documents for customs SO-45573 | Customs is holding SO-45573, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0158 | Update to our order SO-47377 | We have to reduce M8 hex bolts on order SO-47377 to 50 pcs. | Order change / Medium | Other / Medium |
| REQ-0159 | Rates 2027 | Please share the new price list for next year. Low priority. | Price check / Low | Price check / Medium |
| REQ-0163 | Status of SO-41045 | Can you give me the status of delivery for SO-41045? | Delivery status / Medium | Other / Medium |
| REQ-0164 | gasket kit GK-7 - price per unit? | What is your unit price for gasket kit GK-7 at a volume of 100? Whenever it suits you. | Price check / Low | Price check / Medium |
| REQ-0167 | Shipping date SO-44252 | When does SO-44252 leave your warehouse? Whenever it suits you. | Delivery status / Low | Other / Medium |
| REQ-0172 | Shipping date SO-43472 | When does SO-43472 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0174 | Modify SO-40925 | Can you modify SO-40925 so that M8 hex bolts ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0176 | SO-47241 still not here | We are still waiting for SO-47241, it has not arrived. We need this within the hour. | Delivery status / High | Delivery status / Medium |
| REQ-0177 | Technical data hydraulic hose DN12 | Do you have a technical datasheet for hydraulic hose DN12 in German? The truck leaves at 2pm, we need an answer before that. | Missing documents / High | Missing documents / Medium |
| REQ-0179 | Question about invoice SO-46231 | The VAT on your invoice for SO-46231 looks wrong. Low priority. | Billing / Low | Billing / Medium |
| REQ-0180 | Shipping date SO-49597 | When does SO-49597 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0181 | Status of SO-43070 | Can you give me the status of dleivery for SO-43070? | Delivery status / Medium | Other / Medium |
| REQ-0182 | Request for quotation | We kindly ask for your best offer on 20 x cable gland PG9. | Price check / Medium | Other / Medium |
| REQ-0187 | Update to our order SO-45894 | We have to reduce gasket kit GK-7 on order SO-45894 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0188 | Modify SO-49514 | Can you modify SO-49514 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0189 | SO-43291 quantity correction | Small correction for SO-43291: we need 100 pcs, not the amount in the PO. Very urgent! | Order change / High | Other / High |
| REQ-0191 | SO-47888 still not here | We are still waiting for SO-47888, it has not arrived. Very ugrent! | Delivery status / High | Delivery status / Medium |
| REQ-0192 | Technical data pallet wrap 23my | Do you have a technical datasheet for pallet wrap 23my in German? The truck leaves at 2pm, we need an answer before that. | Missing documents / High | Missing documents / Medium |
| REQ-0193 | Modify SO-49703 | Can you modify SO-49703 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0195 | Duplicate charge SO-41484 | We were billed twice for order SO-41484. | Billing / Medium | Other / Medium |
| REQ-0198 | Modify SO-46545 | Can you modify SO-46545 so that cable gland PG9 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0201 | SO-40336 qunatity correction | Small correction for SO-40336: we need 20 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0202 | Question about invoice SO-45100 | The VAT on your invoice for SO-45100 looks wrong. Critical for a shipment tonight. | Billing / High | Billing / Medium |
| REQ-0203 | SO-44785 quantity correction | Small correction for SO-44785: we need 50 pcs, not the amount in the PO. Very urgent! | Order change / High | Other / High |
| REQ-0206 | Request for quotation | We kindly ask for your best offer on 100 x hydraulic hose DN12. | Price check / Medium | Other / Medium |
| REQ-0207 | Update to our order SO-47522 | We have to reduce cable gland PG9 on oredr SO-47522 to 250 pcs. Not time critical. | Order change / Low | Other / Medium |
| REQ-0208 | Duplicate charge SO-42202 | We were billed twice for order SO-42202. | Billing / Medium | Other / Medium |
| REQ-0209 | Modify SO-48735 | Can you modify SO-48735 so that cable gland PG9 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0210 | Supplier survey | Please fill in our annual supplier survey by end of month. Low priority. | Other / Low | Other / Medium |
| REQ-0212 | Duplicate charge SO-47959 | We were billed twice for order SO-47959. | Billing / Medium | Other / Medium |
| REQ-0217 | Update to our order SO-43060 | We have to reduce hydraulic hose DN12 on order SO-43060 to 20 pcs. | Order change / Medium | Other / Medium |
| REQ-0218 | Update to our oredr SO-47270 | We have to reduce M8 hex bolts on order SO-47270 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0219 | Status of SO-49149 | Can you give me the status of delievry for SO-49149? | Delivery status / Medium | Other / Medium |
| REQ-0221 | Documents for customs SO-41153 | Customs is holding SO-41153, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0222 | No delivery note in box | The parcel for SO-46016 came without any delivery note. We need this within the hour. | Missing documents / High | Missing documents / Medium |
| REQ-0223 | Status of SO-41199 | Can you give me the status of delivery for SO-41199? | Delivery status / Medium | Other / Medium |
| REQ-0224 | Modify SO-47446 | Can you modify SO-47446 so that cable gland PG9 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0225 | Documents for customs SO-45509 | Customs is holding SO-45509, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0227 | Request for quotation | We kindly ask for your best offer on 1000 x hydraulic hose DN12. | Price check / Medium | Other / Medium |
| REQ-0230 | Shipping date SO-45587 | When does SO-45587 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0231 | Update to our order SO-40375 | We have to reduce cable gland PG9 on order SO-40375 to 500 pcs. | Order change / Medium | Other / Medium |
| REQ-0233 | Shipping date SO-47121 | When does SO-47121 leave your warehouse? Just for our records. | Delivery status / Low | Other / Medium |
| REQ-0234 | Modify SO-41152 | Can you modify SO-41152 so that sensor module S-40 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0238 | Duplicate charge SO-45028 | We were billed twice for order SO-45028. | Billing / Medium | Other / Medium |
| REQ-0240 | Prices for hydraulic hose DN12 | Could you tell us what 250 pieces of hydraulic hose DN12 would cost us? Whenever it suits you. | Price check / Low | Price check / Medium |
| REQ-0241 | Shipping date SO-41574 | When does SO-41574 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0242 | Documents for customs SO-40101 | Customs is holding SO-40101, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0243 | Update to our order SO-45139 | We have to reduce cable gland PG9 on order SO-45139 to 250 pcs. | Order change / Medium | Other / Medium |
| REQ-0244 | Request for quotation | We kindly ask for your best offer on 100 x gasket kit GK-7. | Price check / Medium | Other / Medium |
| REQ-0246 | Documents for customs SO-44480 | Customs is holding SO-44480, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0247 | SO-47425 quantity correction | Small correction for SO-47425: we need 20 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0248 | Request for quotation | We kindly ask for your best offer on 1000 x M8 hex bolts. | Price check / Medium | Other / Medium |
| REQ-0250 | Rates 2027 | Please share the new pirce list for next year. | Price check / Medium | Other / Medium |
| REQ-0252 | Modify SO-47998 | Can you modify SO-47998 so that pallet wrap 23my ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0253 | Modify SO-47379 | Can you modify SO-47379 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0255 | Documents for customs SO-46561 | Customs is holding SO-46561, we need the commercial documents. The truck leaves at 2pm, we need an answer before that. | Missing documents / High | Other / Medium |
| REQ-0259 | No delivery note in box | The parcel for SO-45920 came without any delivery note. Low priority. | Missing documents / Low | Missing documents / Medium |
| REQ-0260 | SO-49300 still not here | We are still waiting for SO-49300, it has not arrived. Whenever it suits you. | Delivery status / Low | Delivery status / Medium |
| REQ-0262 | SO-44679 still not here | We are still waiting for SO-44679, it has not arrived. The truck leaves at 2pm, we need an answer before that. | Delivery status / High | Delivery status / Medium |
| REQ-0265 | M8 hex bolts - price per unit? | What is your unit price for M8 hex bolts at a volume of 50? We need this within the hour. | Price check / High | Price check / Medium |
| REQ-0266 | Status of SO-41935 | Can you give me the status of dleivery for SO-41935? | Delivery status / Medium | Other / Medium |
| REQ-0267 | SO-41254 quantity correction | Small correction for SO-41254: we need 100 pcs, not the amount in the PO. Not time critical. | Order change / Low | Other / Medium |
| REQ-0269 | Please cancel SO-43132 | Please cancel order SO-43132 completely, the project was stopped. Just for our records. | Order change / Low | Order change / Medium |
| REQ-0270 | Modify SO-45331 | Can you modify SO-45331 so that control relay CR-24 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0271 | SO-46603 quantity correction | Small correction for SO-46603: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0272 | Shipping date SO-43610 | When does SO-43610 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0277 | Update to our order SO-43023 | We have to reduce bearing 6204-2RS on order SO-43023 to 100 pcs. | Order change / Medium | Other / Medium |
| REQ-0278 | Shipping date SO-43234 | When does SO-43234 leave your warehouse? Very urgent! | Delivery status / High | Other / High |
| REQ-0281 | Request for quotation | We kindly ask for your best offer on 50 x gasket kit GK-7. Whenever it suits you. | Price check / Low | Other / Medium |
| REQ-0282 | SO-46164 quantity correction | Small correction for SO-46164: we need 1000 pcs, not the amount in the PO. Very urgent! | Order change / High | Other / High |
| REQ-0283 | Duplicate charge SO-46357 | We were billed twice for order SO-46357. | Billing / Medium | Other / Medium |
| REQ-0284 | Shipping date SO-44982 | When does SO-44982 leave your warehouse? Low priority. | Delivery status / Low | Other / Medium |
| REQ-0285 | Status of SO-43033 | Can you give me the status of delivery for SO-43033? | Delivery status / Medium | Other / Medium |
| REQ-0288 | Update to our order SO-43565 | We have to reduce gasket kit GK-7 on order SO-43565 to 50 pcs. | Order change / Medium | Other / Medium |
| REQ-0289 | M8 hex bolts - price per unit? | What is your unit price for M8 hex bolts at a volume of 500? Just for our records. | Price check / Low | Price check / Medium |
| REQ-0291 | Shipping date SO-49215 | When does SO-49215 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0295 | Shipping date SO-46300 | When does SO-46300 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0299 | SO-46098 quantity correction | Small correction for SO-46098: we need 1000 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0300 | No delivery note in box | The parcel for SO-47692 came without any delivery note. Critical for a shipment tonight. | Missing documents / High | Missing documents / Medium |
| REQ-0301 | Status of SO-49278 | Can you give me the status of delivery for SO-49278? Not time critical. | Delivery status / Low | Other / Medium |
| REQ-0302 | Status of SO-42085 | Can you give me the status of delivery for SO-42085? | Delivery status / Medium | Other / Medium |
| REQ-0308 | SO-40969 quantity correction | Small correction for SO-40969: we need 1000 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0309 | Documents for customs SO-49799 | Customs is holding SO-49799, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0310 | Update to our order SO-48414 | We have to reduce gasket kit GK-7 on order SO-48414 to 20 pcs. | Order change / Medium | Other / Medium |
| REQ-0313 | Update to our order SO-47821 | We have to reduce bearing 6204-2RS on oredr SO-47821 to 250 pcs. | Order change / Medium | Other / Medium |
| REQ-0320 | Track and trace SO-46831 | Please share the tracking link for SO-46831. Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0321 | SO-43974 quantity correction | Small correction for SO-43974: we need 500 pcs, not the amount in the PO. Critical for a shipment tonight. | Order change / High | Other / Medium |
| REQ-0324 | Rates 2027 | Please share the new price list for next year. Not time critical. | Price check / Low | Price check / Medium |
| REQ-0325 | Documents for customs SO-40838 | Customs is holding SO-40838, we need the commercial documents. No rush at all. | Missing documents / Low | Other / Low |
| REQ-0326 | Shipping date SO-42152 | When does SO-42152 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0327 | SO-42812 qauntity correction | Small correction for SO-42812: we need 1000 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0329 | Shipping date SO-44041 | When does SO-44041 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0331 | SO-44702 quantity correction | Small correction for SO-44702: we need 250 pcs, not the amount in the PO. Production is blocked. | Order change / High | Other / High |
| REQ-0332 | Please cancel SO-44688 | Please cancel order SO-44688 completely, the project was stopped. Low priority. | Order change / Low | Order change / Medium |
| REQ-0335 | Technical data bearing 6204-2RS | Do you have a technical datasheet for bearing 6204-2RS in German? Critical for a shipment tonight. | Missing documents / High | Missing documents / Medium |
| REQ-0336 | Duplicate charge SO-40746 | We were billed twice for order SO-40746. No rush at all. | Billing / Low | Other / Low |
| REQ-0337 | Shipping date SO-41656 | When does SO-41656 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0338 | Duplicate charge SO-48031 | We were billed twice for oredr SO-48031. | Billing / Medium | Other / Medium |
| REQ-0339 | Documents for customs SO-44701 | Customs is holding SO-44701, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0340 | Prcies for gasket kit GK-7 | Could you tell us what 20 pieces of gasket kit GK-7 would cost us? | Price check / Medium | Other / Medium |
| REQ-0341 | Please cancel SO-43102 | Please cancel order SO-43102 completely, the project was stopped. Just for our records. | Order change / Low | Order change / Medium |
| REQ-0343 | SO-43267 quantity correction | Small correction for SO-43267: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0345 | Shipping date SO-43211 | When does SO-43211 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0347 | Prices for bearing 6204-2RS | Could you tell us what 250 pieces of bearing 6204-2RS would cost us? Critical for a shipment tonight. | Price check / High | Price check / Medium |
| REQ-0349 | Question about invoice SO-47271 | The VAT on your invoice for SO-47271 looks wrong. Not time critical. | Billing / Low | Billing / Medium |
| REQ-0350 | Duplicate charge SO-49084 | We were billed twice for order SO-49084. The truck leaves at 2pm, we need an answer before that. | Billing / High | Other / Medium |
| REQ-0351 | Update to our order SO-43293 | We have to reduce M8 hex bolts on order SO-43293 to 500 pcs. | Order change / Medium | Other / Medium |
| REQ-0352 | Rates 2027 | Please share the new price list for next year. We need this within the hour. | Price check / High | Price check / Medium |
| REQ-0354 | Status of SO-43731 | Can you give me the status of delivery for SO-43731? | Delivery status / Medium | Other / Medium |
| REQ-0355 | Chagne of bank details | Please note our new company address from 1 January. Not time critical. | Other / Low | Other / Medium |
| REQ-0358 | Status of SO-40189 | Can you give me the status of delivery for SO-40189? No rush at all. | Delivery status / Low | Other / Low |
| REQ-0362 | No delivery note in box | The parcel for SO-46720 came without any delivery note. Low priority. | Missing documents / Low | Missing documents / Medium |
| REQ-0363 | Modify SO-49849 | Can you modify SO-49849 so that gasket kit GK-7 ships in two parts? Low priority. | Order change / Low | Other / Medium |
| REQ-0364 | Documents for customs SO-46344 | Customs is holding SO-46344, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0365 | Request for quotation | We kindly ask for your best offer on 50 x control relay CR-24. | Price check / Medium | Other / Medium |
| REQ-0366 | Request for quotation | We kindly ask for your best offer on 20 x bearing 6204-2RS. Our customer is waiting for this. | Price check / High | Other / High |
| REQ-0369 | Payment terms | Can we switch to 60 days payment terms? Just for our records. | Billing / Low | Billing / Medium |
| REQ-0370 | Request for quotation | We kindly ask for your best offer on 1000 x gasket kit GK-7. Very urgent! | Price check / High | Other / High |
| REQ-0375 | Status of SO-48143 | Can you give me the status of delivery for SO-48143? Whenever it suits you. | Delivery status / Low | Other / Medium |
| REQ-0378 | Technical data bearing 6204-2RS | Do you have a technical datasheet for bearing 6204-2RS in German? Our customer threatens a penalty if this is late. | Missing documents / High | Missing documents / Medium |
| REQ-0380 | Pirces for M8 hex bolts | Could you tell us what 20 pieces of M8 hex bolts would cost us? Production is blocked. | Price check / High | Other / High |
| REQ-0381 | Technical data control relay CR-24 | Do you have a technical daatsheet for control relay CR-24 in German? | Missing documents / Medium | Other / Medium |
| REQ-0382 | Shipping date SO-49957 | When does SO-49957 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0383 | Update to our order SO-49154 | We have to reduce hydraulic hose DN12 on oredr SO-49154 to 20 pcs. | Order change / Medium | Other / Medium |
| REQ-0385 | Change of bank details | Please note our new company address from 1 January. Not time critical. | Other / Low | Other / Medium |
| REQ-0388 | Update to our order SO-43580 | We have to reduce hydraulic hose DN12 on order SO-43580 to 250 pcs. | Order change / Medium | Other / Medium |
| REQ-0390 | Request for quotation | We kindly ask for your best offer on 100 x cable gland PG9. | Price check / Medium | Other / Medium |
| REQ-0396 | Prices for gasket kit GK-7 | Could you tell us what 50 pieces of gasket kit GK-7 would cost us? Whenever it suits you. | Price check / Low | Price check / Medium |
| REQ-0400 | Request for quotation | We kindly ask for your best offer on 500 x cable gland PG9. Critical for a shipment tonight. | Price check / High | Other / Medium |
| REQ-0404 | Question about invoice SO-46850 | The VAT on your invoice for SO-46850 looks wrong. Critical for a shipment tonight. | Billing / High | Billing / Medium |
| REQ-0405 | Please cancel SO-43680 | Please cancel order SO-43680 completely, the project was stopped. Critical for a shipment tonight. | Order change / High | Order change / Medium |
| REQ-0406 | Update to our order SO-48058 | We have to reduce cable gland PG9 on order SO-48058 to 250 pcs. | Order change / Medium | Other / Medium |
| REQ-0411 | SO-48914 quantity correction | Small correction for SO-48914: we need 20 pcs, not the amount in the PO. No rush at all. | Order change / Low | Other / Low |
| REQ-0412 | SO-48920 quantity correction | Small correction for SO-48920: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0413 | Documents for customs SO-48109 | Customs is holding SO-48109, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0414 | Status of SO-47856 | Can you give me the status of delivery for SO-47856? | Delivery status / Medium | Other / Medium |
| REQ-0418 | Update to our order SO-44935 | We have to reduce sensor module S-40 on order SO-44935 to 100 pcs. We need this within the hour. | Order change / High | Other / Medium |
| REQ-0421 | Update to our order SO-45725 | We have to reduce control relay CR-24 on order SO-45725 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0422 | Shipping date SO-49325 | When does SO-49325 leave your warehouse? Not time critical. | Delivery status / Low | Other / Medium |
| REQ-0423 | SO-49112 quantity correction | Small correction for SO-49112: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0429 | Modify SO-47933 | Can you modify SO-47933 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0430 | Update to our order SO-40938 | We have to reduce hydraulic hose DN12 on order SO-40938 to 50 pcs. Not time critical. | Order change / Low | Other / Medium |
| REQ-0431 | Shipping date SO-46045 | When does SO-46045 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0432 | SO-45399 quantity correction | Small correction for SO-45399: we need 20 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0433 | Status of SO-43483 | Can you give me the status of delivery for SO-43483? | Delivery status / Medium | Other / Medium |
| REQ-0434 | Status of SO-41482 | Can you give me the status of delivery for SO-41482? | Delivery status / Medium | Other / Medium |
| REQ-0435 | Update to our order SO-49137 | We have to reduce cable gland PG9 on order SO-49137 to 20 pcs. | Order change / Medium | Other / Medium |
| REQ-0436 | Rates 2027 | Please share the new price list for next year. Production stops tomorrow morning without it. | Price check / High | Price check / Medium |
| REQ-0439 | Visit at our site | Our engineer would like to visit your plant in March. Whenever it suits you. | Other / Low | Other / Medium |
| REQ-0440 | Documents for customs SO-40013 | Customs is holding SO-40013, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0442 | Update to our order SO-49003 | We have to reduce pallet wrap 23my on order SO-49003 to 100 pcs. | Order change / Medium | Other / Medium |
| REQ-0446 | SO-48698 still not here | We are still waiting for SO-48698, it has not arrived. Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0448 | Modify SO-42001 | Can you modify SO-42001 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0449 | SO-40501 quantity correction | Small correction for SO-40501: we need 20 pcs, not the amount in the PO. The truck leaves at 2pm, we need an answer before that. | Order change / High | Other / Medium |
| REQ-0450 | Duplicate charge SO-42657 | We were billed twice for order SO-42657. Not time critical. | Billing / Low | Other / Medium |
| REQ-0451 | Modify SO-43912 | Can you modify SO-43912 so that bearing 6204-2RS ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0452 | Update to our order SO-49742 | We have to reduce control relay CR-24 on order SO-49742 to 50 pcs. | Order change / Medium | Other / Medium |
| REQ-0453 | Visit at our site | Our engineer would like to visit your plant in March. Low priority. | Other / Low | Other / Medium |
| REQ-0454 | SO-42252 quantity correction | Small correction for SO-42252: we need 100 pcs, not the amount in the PO. Very urgent! | Order change / High | Other / High |
| REQ-0455 | Credit for return SO-42759 | When will we get the credit note for the returned pallet wrap 23my? Our customer threatens a penalty if this is late. | Billing / High | Billing / Medium |
| REQ-0456 | Request for quotation | We kindly ask for your best offer on 50 x sensor module S-40. Production stops tomorrow morning without it. | Price check / High | Other / Medium |
| REQ-0464 | Shipping date SO-43006 | When does SO-43006 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0465 | Change of bank details | Please note our new company address from 1 January. Not time critical. | Other / Low | Other / Medium |
| REQ-0468 | Documents for customs SO-49096 | Customs is holding SO-49096, we need the commercial documents. | Missing documents / Medium | Other / Medium |
| REQ-0471 | Question about invoice SO-49395 | The VAT on your invoice for SO-49395 looks wrong. We need this within the hour. | Billing / High | Billing / Medium |
| REQ-0473 | SO-46436 quantity correction | Small correction for SO-46436: we need 50 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0474 | Shipping date SO-40147 | When does SO-40147 leave your warehouse? | Delivery status / Medium | Other / Medium |
| REQ-0476 | Request for quotation | We kindly ask for your best offer on 1000 x sensor module S-40. | Price check / Medium | Other / Medium |
| REQ-0478 | SO-41954 quantity correction | Small correction for SO-41954: we need 250 pcs, not the amount in the PO. Critical for a shipment tonight. | Order change / High | Other / Medium |
| REQ-0479 | SO-49158 quantity correction | Small correction for SO-49158: we need 20 pcs, not the amount in the PO. | Order change / Medium | Other / Medium |
| REQ-0480 | Modify SO-47963 | Can you modify SO-47963 so that bearing 6204-2RS ships in two parts? Production is blocked. | Order change / High | Other / High |
| REQ-0485 | Modify SO-48829 | Can you modify SO-48829 so that bearing 6204-2RS ships in two parts? Low priority. | Order change / Low | Other / Medium |
| REQ-0486 | Update to our order SO-40012 | We have to reduce hydraulic hose DN12 on order SO-40012 to 50 pcs. Production is blocked. | Order change / High | Other / High |
| REQ-0487 | Shipping date SO-49221 | When does SO-49221 leave your warehouse? Production is blocked. | Delivery status / High | Other / High |
| REQ-0488 | Update to our order SO-48809 | We have to reduce control relay CR-24 on order SO-48809 to 1000 pcs. | Order change / Medium | Other / Medium |
| REQ-0490 | Prices for control relay CR-24 | Could you tell us what 20 pieces of control relay CR-24 would cost us? Production stops tomorrow morning without it. | Price check / High | Price check / Medium |
| REQ-0491 | Modify SO-45321 | Can you modify SO-45321 so that gasket kit GK-7 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0493 | Update to our order SO-46450 | We have to reduce hydraulic hose DN12 on order SO-46450 to 250 pcs. | Order change / Medium | Other / Medium |
| REQ-0494 | Status of SO-40515 | Can you give me the status of delivery for SO-40515? Whenever it suits you. | Delivery status / Low | Other / Medium |
| REQ-0495 | Modify SO-41860 | Can you modify SO-41860 so that sensor module S-40 ships in two parts? | Order change / Medium | Other / Medium |
| REQ-0500 | Duplicate charge SO-49156 | We were billed twice for order SO-49156. | Billing / Medium | Other / Medium |
