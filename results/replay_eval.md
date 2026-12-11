# Live replay through the intake flow

50 labelled synthetic requests sent as emails to the intake mailbox and routed by Flow 1 (sample: `data/replay_sample.csv`). Latency = ticket created time minus email received time.

| metric | value |
|---|---|
| category correct (vs label) | 50/50 = 100% |
| priority correct (vs label) | 50/50 = 100% |
| flow result identical to Python spec | 50/50 = 100% |
| email to ticket, median | 22 s |
| email to ticket, max | 30 s |
| tickets created in under 60 s | 50/50 |

| request | label | flow | python spec | seconds |
|---|---|---|---|---|
| REQ-0003 | Delivery status / High | Delivery status / High | Delivery status / High | 23 |
| REQ-0033 | Order change / Medium | Order change / Medium | Order change / Medium | 19 |
| REQ-0036 | Billing / Medium | Billing / Medium | Billing / Medium | 22 |
| REQ-0044 | Price check / Medium | Price check / Medium | Price check / Medium | 19 |
| REQ-0046 | Missing documents / High | Missing documents / High | Missing documents / High | 22 |
| REQ-0051 | Price check / Medium | Price check / Medium | Price check / Medium | 20 |
| REQ-0079 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 30 |
| REQ-0097 | Price check / Low | Price check / Low | Price check / Low | 20 |
| REQ-0114 | Other / Medium | Other / Medium | Other / Medium | 20 |
| REQ-0115 | Billing / Medium | Billing / Medium | Billing / Medium | 21 |
| REQ-0117 | Missing documents / Medium | Missing documents / Medium | Missing documents / Medium | 22 |
| REQ-0125 | Missing documents / Medium | Missing documents / Medium | Missing documents / Medium | 29 |
| REQ-0137 | Order change / Medium | Order change / Medium | Order change / Medium | 30 |
| REQ-0163 | Other / Medium | Other / Medium | Other / Medium | 21 |
| REQ-0164 | Billing / Medium | Billing / Medium | Billing / Medium | 20 |
| REQ-0169 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 29 |
| REQ-0172 | Missing documents / Medium | Missing documents / Medium | Missing documents / Medium | 23 |
| REQ-0173 | Billing / Medium | Billing / Medium | Billing / Medium | 20 |
| REQ-0178 | Missing documents / Medium | Missing documents / Medium | Missing documents / Medium | 22 |
| REQ-0187 | Billing / Medium | Billing / Medium | Billing / Medium | 30 |
| REQ-0220 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 19 |
| REQ-0221 | Price check / High | Price check / High | Price check / High | 21 |
| REQ-0223 | Billing / High | Billing / High | Billing / High | 21 |
| REQ-0243 | Price check / High | Price check / High | Price check / High | 25 |
| REQ-0255 | Price check / Medium | Price check / Medium | Price check / Medium | 30 |
| REQ-0276 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 22 |
| REQ-0286 | Delivery status / High | Delivery status / High | Delivery status / High | 27 |
| REQ-0310 | Other / Medium | Other / Medium | Other / Medium | 19 |
| REQ-0312 | Delivery status / Low | Delivery status / Low | Delivery status / Low | 27 |
| REQ-0326 | Billing / Medium | Billing / Medium | Billing / Medium | 21 |
| REQ-0327 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 30 |
| REQ-0330 | Price check / Medium | Price check / Medium | Price check / Medium | 23 |
| REQ-0347 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 21 |
| REQ-0354 | Price check / Medium | Price check / Medium | Price check / Medium | 22 |
| REQ-0355 | Delivery status / Medium | Delivery status / Medium | Delivery status / Medium | 26 |
| REQ-0393 | Billing / Medium | Billing / Medium | Billing / Medium | 30 |
| REQ-0407 | Order change / High | Order change / High | Order change / High | 23 |
| REQ-0409 | Order change / Medium | Order change / Medium | Order change / Medium | 22 |
| REQ-0423 | Order change / Medium | Order change / Medium | Order change / Medium | 18 |
| REQ-0427 | Delivery status / Low | Delivery status / Low | Delivery status / Low | 22 |
| REQ-0439 | Other / Low | Other / Low | Other / Low | 27 |
| REQ-0443 | Order change / High | Order change / High | Order change / High | 22 |
| REQ-0457 | Order change / Medium | Order change / Medium | Order change / Medium | 22 |
| REQ-0458 | Price check / Medium | Price check / Medium | Price check / Medium | 23 |
| REQ-0469 | Price check / Medium | Price check / Medium | Price check / Medium | 19 |
| REQ-0475 | Order change / Medium | Order change / Medium | Order change / Medium | 19 |
| REQ-0477 | Missing documents / High | Missing documents / High | Missing documents / High | 24 |
| REQ-0493 | Other / Low | Other / Low | Other / Low | 25 |
| REQ-0497 | Price check / High | Price check / High | Price check / High | 24 |
| REQ-0498 | Missing documents / High | Missing documents / High | Missing documents / High | 17 |
