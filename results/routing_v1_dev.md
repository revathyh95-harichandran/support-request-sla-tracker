# Routing evaluation

Synthetic data: 500 labelled requests (`data/requests.csv`), 36 active rules (`data/routing_rules_v1.csv`). Reproduce with `python data/evaluate_routing.py --requests data/requests.csv --rules data/routing_rules_v1.csv --out results/routing_v1_dev.md`.

| metric | value |
|---|---|
| category accuracy | 388/500 = 77.6% |
| priority accuracy | 448/500 = 89.6% |
| category and priority both right | 347/500 = 69.4% |
| High-priority requests flagged High | 62/94 = 66.0% |

## Category confusion table

| true \ predicted | Price check | Order change | Missing documents | Billing | Delivery status | Other | recall |
|---|---|---|---|---|---|---|---|
| **Price check** | 80 | 0 | 0 | 0 | 0 | 39 | 67% |
| **Order change** | 0 | 81 | 0 | 0 | 0 | 21 | 79% |
| **Missing documents** | 0 | 0 | 60 | 0 | 0 | 11 | 85% |
| **Billing** | 7 | 0 | 0 | 48 | 0 | 15 | 69% |
| **Delivery status** | 0 | 0 | 0 | 0 | 87 | 19 | 82% |
| **Other** | 0 | 0 | 0 | 0 | 0 | 32 | 100% |
| precision | 92% | 100% | 100% | 100% | 100% | 23% | |


## Priority confusion table

| true \ predicted | High | Medium | Low | recall |
|---|---|---|---|---|
| **High** | 62 | 32 | 0 | 66% |
| **Medium** | 0 | 325 | 0 | 100% |
| **Low** | 0 | 20 | 61 | 75% |
| precision | 100% | 86% | 100% | |


## Misrouted requests (153)

| id | subject | body (first line) | true | predicted |
|---|---|---|---|---|
| REQ-0005 | When will SO-41204 come? | Our warehouse is asking when SO-41204 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0008 | Amend PO SO-46895 | We need to amend PO SO-46895, add 500 x bearing 6204-2RS. Production stops tomorrow morning without it. | Order change / High | Order change / Medium |
| REQ-0016 | Proof of delivery for SO-46214 | Our accounts team needs proof of delivery for order SO-46214. Whenever it suits you. | Missing documents / Low | Missing documents / Medium |
| REQ-0019 | Overcharged on SO-46887 | I think we were charged twice for SO-46887. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0020 | Cost of sensor module S-40 | How much does sensor module S-40 cost per unit at 1000 pcs? | Price check / Medium | Other / Medium |
| REQ-0027 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 100 pcs? | Price check / Medium | Other / Medium |
| REQ-0030 | Datasheet request | Can you send the datasheet for sensor module S-40? Our customer threatens a penalty if this is late. | Missing documents / High | Missing documents / Medium |
| REQ-0034 | Re: offer SO-40797 | Is the offer from last month still valid for sensor module S-40? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0041 | New delivery address for SO-42572 | Please update the delivery address for order SO-42572 to our warehouse in Halle. Whenever it suits you. | Order change / Low | Order change / Medium |
| REQ-0042 | Change order SO-47372 | Please change order SO-47372: quantity of control relay CR-24 should be 1000 instead. Just for our records. | Order change / Low | Order change / Medium |
| REQ-0051 | Re: offer SO-45739 | Is the offer from last month still valid for bearing 6204-2RS? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0053 | Add item to SO-48542 | Can you still add 1000 x cable gland PG9 to order SO-48542 before it ships? | Order change / Medium | Other / Medium |
| REQ-0054 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 250 pcs? URGENT please. | Price check / High | Other / High |
| REQ-0057 | Add item to SO-49682 | Can you still add 250 x gasket kit GK-7 to order SO-49682 before it ships? | Order change / Medium | Other / Medium |
| REQ-0058 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 250 pcs? | Price check / Medium | Other / Medium |
| REQ-0059 | When will SO-44543 come? | Our warehouse is asking when SO-44543 will be delivered. No rush. | Delivery status / Low | Other / Low |
| REQ-0064 | When will SO-48026 come? | Our warehouse is asking when SO-48026 will be delivered. No rush. | Delivery status / Low | Other / Low |
| REQ-0071 | Add item to SO-45038 | Can you still add 50 x hydraulic hose DN12 to order SO-45038 before it ships? | Order change / Medium | Other / Medium |
| REQ-0078 | Amend PO SO-41262 | We need to amend PO SO-41262, add 250 x control relay CR-24. Whenever it suits you. | Order change / Low | Order change / Medium |
| REQ-0082 | When will SO-43010 come? | Our warehouse is asking when SO-43010 will be delivered. URGENT please. | Delivery status / High | Other / High |
| REQ-0084 | Cost of sensor module S-40 | How much does sensor module S-40 cost per unit at 1000 pcs? No rush. | Price check / Low | Other / Low |
| REQ-0086 | Overcharged on SO-45657 | I think we were charged twice for SO-45657. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0087 | Packing list missing | Shipment for SO-42969 arrived without a packing list. Our line is down. | Missing documents / High | Missing documents / Medium |
| REQ-0088 | Re: offer SO-46877 | Is the offer from last month still valid for pallet wrap 23my? We would like to order soon. Our customer threatens a penalty if this is late. | Price check / High | Other / Medium |
| REQ-0094 | Overcharged on SO-41376 | I think we were charged twice for SO-41376. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0096 | Overcharged on SO-46627 | I think we were charged twice for SO-46627. Can finance look at it? We are blocked until we have this. | Billing / High | Other / High |
| REQ-0098 | Overcharged on SO-43476 | I think we were charged twice for SO-43476. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0105 | Cost of cable gland PG9 | How much does cable gland PG9 cost per unit at 250 pcs? Please answer asap. | Price check / High | Other / High |
| REQ-0108 | Datasheet request | Can you send the datasheet for control relay CR-24? Our customer threatens a penalty if this is late. | Missing documents / High | Missing documents / Medium |
| REQ-0111 | Price request M8 hex bolts | Hello, can you send me your current price for 250 pcs of M8 hex bolts? Thanks Whenever it suits you. | Price check / Low | Price check / Medium |
| REQ-0118 | Order SO-43365 not arrived | Order SO-43365 has not arrived at our site. Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0120 | Docs for SO-41392 | Customs is asking for the export paperwork for SO-41392. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0123 | Invoice SO-41596 | We received invoice for SO-41596 twice. Please check. Whenever it suits you. | Billing / Low | Billing / Medium |
| REQ-0126 | Order SO-47157 - quantity | Could you change the quantity on order SO-47157 to 1000 pcs? Our customer threatens a penalty if this is late. | Order change / High | Order change / Medium |
| REQ-0127 | Docs for SO-43267 | Customs is asking for the export paperwork for SO-43267. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0128 | Has SO-49692 shipped? | Has order SO-49692 shipped yet? Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0130 | When will SO-47607 come? | Our warehouse is asking when SO-47607 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0135 | Overcharged on SO-44381 | I think we were charged twice for SO-44381. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0139 | When will SO-41605 come? | Our warehouse is asking when SO-41605 will be delivered. Need it today. | Delivery status / High | Other / High |
| REQ-0142 | Cost of hydraulic hose DN12 | How much does hydraulic hose DN12 cost per unit at 500 pcs? Our line is down. | Price check / High | Other / Medium |
| REQ-0144 | Cancel line 2 of SO-44089 | We need to cancel line 2 (hydraulic hose DN12) on order SO-44089. Our customer threatens a penalty if this is late. | Order change / High | Order change / Medium |
| REQ-0145 | Has SO-43769 shipped? | Has order SO-43769 shipped yet? Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0150 | Re: offer SO-40173 | Is the offer from last month still valid for M8 hex bolts? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0151 | Docs for SO-47517 | Customs is asking for the export paperwork for SO-47517. Can you share it? FYI. | Missing documents / Low | Other / Low |
| REQ-0154 | Add item to SO-45905 | Can you still add 20 x cable gland PG9 to order SO-45905 before it ships? | Order change / Medium | Other / Medium |
| REQ-0156 | When will SO-44485 come? | Our warehouse is asking when SO-44485 will be delivered. This is urgent. | Delivery status / High | Other / High |
| REQ-0157 | Wrong prcie on invoice | The price on the invoice for SO-40301 is higher than in the order confirmation. | Billing / Medium | Price check / Medium |
| REQ-0162 | Cancel line 2 of SO-45981 | We need to cancel line 2 (gasket kit GK-7) on order SO-45981. The truck leaves at 2pm, we need an answer before that. | Order change / High | Order change / Medium |
| REQ-0170 | Order SO-43728 not arrived | Order SO-43728 has not arrived at our site. Our customer threatens a penalty if this is late. | Delivery status / High | Delivery status / Medium |
| REQ-0172 | Docs for SO-41560 | Customs is asking for the export paperwork for SO-41560. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0176 | When will SO-42631 come? | Our warehouse is asking when SO-42631 will be delivered. When you have time. | Delivery status / Low | Other / Low |
| REQ-0179 | Price request sensor module S-40 | Hello, can you send me your current price for 1000 pcs of sensor module S-40? Thanks Our line is down. | Price check / High | Price check / Medium |
| REQ-0180 | Where is my order SO-40308? | Where is my order SO-40308? It was due yesterday. The truck leaves at 2pm, we need an answer before that. | Delivery status / High | Delivery status / Medium |
| REQ-0182 | Re: offer SO-40815 | Is the offer from last month still valid for hydraulic hose DN12? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0183 | Cost of pallet wrap 23my | How much does pallet wrap 23my cost per unit at 20 pcs? This is urgent. | Price check / High | Other / High |
| REQ-0184 | Add item to SO-43115 | Can you still add 1000 x cable gland PG9 to oredr SO-43115 before it ships? | Order change / Medium | Other / Medium |
| REQ-0185 | Add item to SO-44374 | Can you still add 500 x hydraulic hose DN12 to order SO-44374 before it ships? Our customer threatens a penalty if this is late. | Order change / High | Other / Medium |
| REQ-0186 | Overcharged on SO-41075 | I think we were charged twice for SO-41075. Can finance look at it? URGENT please. | Billing / High | Other / High |
| REQ-0187 | Overcharged on SO-46594 | I think we were charged twice for SO-46594. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0188 | Cost of hydraulic hose DN12 | How much does hydraulic hose DN12 cost per unit at 250 pcs? | Price check / Medium | Other / Medium |
| REQ-0189 | Cost of gasket kit GK-7 | How much does gasket kit GK-7 cost per unit at 50 pcs? | Price check / Medium | Other / Medium |
| REQ-0191 | Docs for SO-46981 | Customs is asking for the export paperwork for SO-46981. Can you share it? Just for our records. | Missing documents / Low | Other / Medium |
| REQ-0192 | When will SO-46434 come? | Our warehouse is asking when SO-46434 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0194 | Cost of cable gland PG9 | How much does cable gland PG9 cost per unit at 1000 pcs? Next week is fine. | Price check / Low | Other / Low |
| REQ-0195 | Add item to SO-45169 | Can you still add 50 x M8 hex bolts to order SO-45169 before it ships? | Order change / Medium | Other / Medium |
| REQ-0198 | Re: offer SO-46793 | Is the offer from last month still valid for gasket kit GK-7? We would like to order soon. Just for our records. | Price check / Low | Other / Medium |
| REQ-0199 | When will SO-42131 come? | Our warehouse is asking when SO-42131 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0201 | Order SO-41363 not arrived | Order SO-41363 has not arrived at our site. Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0202 | Re: offer SO-45927 | Is the offer from last month still valid for control relay CR-24? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0209 | Add item to SO-49861 | Can you still add 100 x control relay CR-24 to order SO-49861 before it ships? | Order change / Medium | Other / Medium |
| REQ-0210 | Cost of control relay CR-24 | How much does control relay CR-24 cost per unit at 20 pcs? | Price check / Medium | Other / Medium |
| REQ-0211 | Cost of pallet wrap 23my | How much does pallet wrap 23my cost per unit at 1000 pcs? | Price check / Medium | Other / Medium |
| REQ-0212 | When will SO-46999 come? | Our warehouse is asking when SO-46999 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0215 | Re: offer SO-45115 | Is the offer from last month still valid for bearing 6204-2RS? We would like to order soon. Need it today. | Price check / High | Other / High |
| REQ-0223 | Wrong price on invoice | The price on the invoice for SO-42267 is higher than in the order confirmation. Customer waiting on the phone. | Billing / High | Price check / High |
| REQ-0225 | Overcharged on SO-45946 | I think we were charged twice for SO-45946. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0227 | Re: offer SO-41567 | Is the offer from last month still valid for bearing 6204-2RS? We would like to order soon. Our customer threatens a penalty if this is late. | Price check / High | Other / Medium |
| REQ-0230 | Re: offer SO-49975 | Is the offer from last month still valid for M8 hex bolts? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0232 | Change odrer SO-49674 | Please change order SO-49674: quantity of M8 hex bolts should be 50 instead. Just for our records. | Order change / Low | Order change / Medium |
| REQ-0234 | Re: offer SO-40977 | Is the offer from last month still valid for cable gland PG9? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0236 | Datasheet request | Can you send the datasheet for hydraulic hose DN12? Just for our records. | Missing documents / Low | Missing documents / Medium |
| REQ-0239 | Where is my order SO-41843? | Where is my order SO-41843? It was due yesterday. Whenever it suits you. | Delivery status / Low | Delivery status / Medium |
| REQ-0241 | Docs for SO-40981 | Customs is asking for the export paperwork for SO-40981. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0242 | Order SO-42717 not arrived | Order SO-42717 has not arrived at our site. Our customer threatens a penalty if this is late. | Delivery status / High | Delivery status / Medium |
| REQ-0247 | Order SO-42893 - quantity | Could you change the quantity on order SO-42893 to 250 pcs? Our customer threatens a penalty if this is late. | Order change / High | Order change / Medium |
| REQ-0248 | Invoice SO-44631 | We received invoice for SO-44631 twice. Please check. The truck leaves at 2pm, we need an answer before that. | Billing / High | Billing / Medium |
| REQ-0257 | Docs for SO-47777 | Customs is asking for the export paperwork for SO-47777. Can you share it? Our customer threatens a penalty if this is late. | Missing documents / High | Other / Medium |
| REQ-0258 | Add item to SO-43700 | Can you still add 1000 x cable gland PG9 to order SO-43700 before it ships? | Order change / Medium | Other / Medium |
| REQ-0260 | When will SO-44920 come? | Our warehouse is asking when SO-44920 will be delivered. FYI. | Delivery status / Low | Other / Low |
| REQ-0262 | Cost of cable gland PG9 | How much does cable gland PG9 cost per unit at 250 pcs? | Price check / Medium | Other / Medium |
| REQ-0269 | Add item to SO-48850 | Can you still add 500 x gasket kit GK-7 to order SO-48850 before it ships? | Order change / Medium | Other / Medium |
| REQ-0274 | Add item to SO-45207 | Can you still add 50 x sensor module S-40 to order SO-45207 before it ships? Please answer asap. | Order change / High | Other / High |
| REQ-0277 | Cost of sensor module S-40 | How much does sensor module S-40 cost per unit at 250 pcs? | Price check / Medium | Other / Medium |
| REQ-0279 | New deilvery address for SO-43389 | Please update the delivery address for order SO-43389 to our warehouse in Halle. Our line is down. | Order change / High | Order change / Medium |
| REQ-0281 | Add item to SO-40693 | Can you still add 20 x gasket kit GK-7 to order SO-40693 before it ships? | Order change / Medium | Other / Medium |
| REQ-0285 | Docs for SO-48745 | Customs is asking for the export paperwork for SO-48745. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0288 | Order SO-41419 - quantity | Could you cahnge the quantity on order SO-41419 to 250 pcs? | Order change / Medium | Other / Medium |
| REQ-0291 | When will SO-42224 come? | Our warehouse is asking when SO-42224 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0293 | Proof of delivery for SO-49363 | Our accounts team needs proof of delivery for order SO-49363. The truck leaves at 2pm, we need an answer before that. | Missing documents / High | Missing documents / Medium |
| REQ-0294 | Overcharged on SO-40852 | I think we were charged twice for SO-40852. Can finance look at it? This is urgent. | Billing / High | Other / High |
| REQ-0299 | Cost of pallet wrap 23my | How much does pallet wrap 23my cost per unit at 500 pcs? Our customer threatens a penalty if this is late. | Price check / High | Other / Medium |
| REQ-0308 | Quote needed | Please quote 250 x bearing 6204-2RS incl. delivery to our plant. Whenever it suits you. | Price check / Low | Price check / Medium |
| REQ-0309 | Cost of pallet wrap 23my | How much does pallet wrap 23my cost per unit at 50 pcs? | Price check / Medium | Other / Medium |
| REQ-0314 | Certificate missing SO-47381 | The material certificate for hydraulic hose DN12 on order SO-47381 was not in the shipment. Our line is down. | Missing documents / High | Missing documents / Medium |
| REQ-0315 | Cost of control relay CR-24 | How much does control relay CR-24 cost per unit at 20 pcs? Just for our records. | Price check / Low | Other / Medium |
| REQ-0317 | Add item to SO-47054 | Can you still add 500 x bearing 6204-2RS to order SO-47054 before it ships? | Order change / Medium | Other / Medium |
| REQ-0321 | Add item to SO-45925 | Can you still add 1000 x sensor module S-40 to order SO-45925 before it ships? URGENT please. | Order change / High | Other / High |
| REQ-0327 | When will SO-42784 come? | Our warehouse is asking when SO-42784 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0328 | Tracking number SO-41545 | Can you send the trakcing number for SO-41545? Whenever it suits you. | Delivery status / Low | Delivery status / Medium |
| REQ-0331 | Docs for SO-48154 | Customs is asking for the export paperwork for SO-48154. Can you share it? FYI. | Missing documents / Low | Other / Low |
| REQ-0332 | Add item to SO-45276 | Can you still add 20 x hydraulic hose DN12 to order SO-45276 before it ships? | Order change / Medium | Other / Medium |
| REQ-0333 | Add item to SO-47808 | Can you still add 500 x pallet wrap 23my to order SO-47808 before it ships? | Order change / Medium | Other / Medium |
| REQ-0337 | Payment confirmation | Can you confirm you received our payment for SO-42529? Whenever it suits you. | Billing / Low | Billing / Medium |
| REQ-0341 | Cost of gasket kit GK-7 | How much does gasket kit GK-7 cost per unit at 500 pcs? Production stops tomorrow morning without it. | Price check / High | Other / Medium |
| REQ-0354 | Re: offer SO-42430 | Is the offer from last month still valid for hydraulic hose DN12? We would like to order soon. | Price check / Medium | Other / Medium |
| REQ-0358 | Overcharged on SO-49954 | I think we were charged twice for SO-49954. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0362 | Re: offer SO-48281 | Is the offer from last month still valid for sensor module S-40? We would like to order soon. We are blocked until we have this. | Price check / High | Other / High |
| REQ-0366 | Add item to SO-41462 | Can you still add 250 x sensor module S-40 to order SO-41462 before it ships? | Order change / Medium | Other / Medium |
| REQ-0368 | Meeting next month | Would you be available for a review meeting in your office next month? Whenever it suits you. | Other / Low | Other / Medium |
| REQ-0369 | Has SO-44444 shipped? | Has order SO-44444 shipped yet? Our line is down. | Delivery status / High | Delivery status / Medium |
| REQ-0371 | When will SO-49439 come? | Our warehouse is asking when SO-49439 will be delivered. When you have time. | Delivery status / Low | Other / Low |
| REQ-0372 | Cancel line 2 of SO-43706 | We need to cancel line 2 (cable gland PG9) on order SO-43706. Our line is down. | Order change / High | Order change / Medium |
| REQ-0376 | Wrong price on invoice | The price on the invoice for SO-49349 is higher than in the order confirmation. | Billing / Medium | Price check / Medium |
| REQ-0381 | Amend PO SO-40986 | We need to amend PO SO-40986, add 50 x hydraulic hose DN12. Our customer threatens a penalty if this is late. | Order change / High | Order change / Medium |
| REQ-0385 | Docs for SO-48041 | Customs is asking for the export paperwork for SO-48041. Can you share it? Next week is fine. | Missing documents / Low | Other / Low |
| REQ-0392 | Overcharged on SO-44295 | I think we were charged twice for SO-44295. Can finance look at it? URGENT please. | Billing / High | Other / High |
| REQ-0393 | Overcharged on SO-46271 | I think we were charged twice for SO-46271. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0395 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 250 pcs? We are blocked until we have this. | Price check / High | Other / High |
| REQ-0396 | Add item to SO-42676 | Can you still add 50 x M8 hex bolts to order SO-42676 before it ships? | Order change / Medium | Other / Medium |
| REQ-0398 | New delivery address for SO-45785 | Please update the delivery address for order SO-45785 to our warehouse in Halle. The truck leaves at 2pm, we need an answer before that. | Order change / High | Order change / Medium |
| REQ-0402 | Cost of hydraulic hose DN12 | How much does hydraulic hose DN12 cost per unit at 1000 pcs? Production stops tomorrow morning without it. | Price check / High | Other / Medium |
| REQ-0403 | Overcharged on SO-41234 | I think we were charged twice for SO-41234. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0405 | Wrong price on invoice | The price on the invoice for SO-46760 is higher than in the order confirmation. FYI. | Billing / Low | Price check / Low |
| REQ-0408 | When will SO-44521 come? | Our warehouse is asking when SO-44521 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0411 | Wrong price on invoice | The price on the invoice for SO-44494 is higher than in the order confirmation. When you have time. | Billing / Low | Price check / Low |
| REQ-0419 | Overcharged on SO-43290 | I think we were charged twice for SO-43290. Can finance look at it? | Billing / Medium | Other / Medium |
| REQ-0427 | When will SO-41923 come? | Our warehouse is asking when SO-41923 will be delivered. When you have time. | Delivery status / Low | Other / Low |
| REQ-0432 | Re: offer SO-49884 | Is the offer from last month still valid for cable gland PG9? We would like to order soon. Customer waiting on the phone. | Price check / High | Other / High |
| REQ-0441 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 100 pcs? | Price check / Medium | Other / Medium |
| REQ-0448 | When will SO-43695 come? | Our warehouse is asking when SO-43695 will be delivered. | Delivery status / Medium | Other / Medium |
| REQ-0451 | Re: offer SO-40042 | Is the offer from last month still valid for M8 hex bolts? We would like to order soon. We are blocked until we have this. | Price check / High | Other / High |
| REQ-0452 | Add item to SO-49874 | Can you still add 100 x pallet wrap 23my to order SO-49874 before it ships? | Order change / Medium | Other / Medium |
| REQ-0453 | ETA for SO-40268 | What is the ETA for the M8 hex bolts on SO-40268? Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0467 | Wrong price on invoice | The price on the invoice for SO-48624 is higher than in the order confirmation. Please answer asap. | Billing / High | Price check / High |
| REQ-0468 | Docs for SO-46839 | Customs is asking for the export paperwork for SO-46839. Can you share it? | Missing documents / Medium | Other / Medium |
| REQ-0475 | Add item to SO-47144 | Can you still add 500 x M8 hex bolts to order SO-47144 before it ships? | Order change / Medium | Other / Medium |
| REQ-0477 | Packing list missing | Shipment for SO-48977 arrived without a packing list. Our customer threatens a penalty if this is late. | Missing documents / High | Missing documents / Medium |
| REQ-0478 | When will SO-47273 come? | Our warehouse is asking when SO-47273 will be delivered. Next week is fine. | Delivery status / Low | Other / Low |
| REQ-0482 | Cost of bearing 6204-2RS | How much does bearing 6204-2RS cost per unit at 500 pcs? | Price check / Medium | Other / Medium |
| REQ-0487 | Has SO-44947 shipped? | Has order SO-44947 shipped yet? Just for our records. | Delivery status / Low | Delivery status / Medium |
| REQ-0492 | Wrong price on invoice | The price on the invoice for SO-49354 is higher than in the order confirmation. Need it today. | Billing / High | Price check / High |
| REQ-0494 | Pricing for next year | We are planning our budget. What will the pricing for pallet wrap 23my be from January? Our customer threatens a penalty if this is late. | Price check / High | Price check / Medium |
| REQ-0497 | Cost of M8 hex bolts | How much does M8 hex bolts cost per unit at 50 pcs? URGENT please. | Price check / High | Other / High |
