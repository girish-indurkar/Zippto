# Executive Memo: Zippto Night Owl (00:00–04:00 IST)

**To:** Chief Financial Officer, Zippto  
**From:** Senior Data Analyst  
**Date:** December 26, 2026  
**Subject:** Strategic Recommendation on Night Owl Delivery Service  

---

## Recommendation: **Modify & Selectively Shut Down**

**Do not keep Night Owl running as-is, and discontinue the Free Delivery promotion immediately.** Instead:
1. **Discontinue Free Delivery:** Free delivery lifts night order frequency (+14.86%), but erodes pre-store contribution margin per user—and lifts decay from Week 1 to Week 8.
2. **Shut down Night Owl in Gurugram and Hyderabad:** Both cities lose **−₹50.65** and **−₹52.14** per night order (excluding refunds) due to low order density (~23 orders/store-night vs. ~47 needed to break even on ₹2,300/store/night fixed cost).
3. **Keep Bengaluru and Mumbai on a strict trial with volume & margin targets:** Bengaluru (**−₹1.77/order** excl. refunds) and Mumbai (**−₹9.41/order** excl. refunds) are near breakeven; removing free delivery brings Bengaluru positive and Mumbai near breakeven before refunds.

---

## 3 Data-Backed Pieces of Evidence

1. **Night Owl Unit Economics Are Negative Overall (56 Nights, 29,343 Night Orders):**
   - Night orders represent **16.89%** of post-launch volume, with an **85.72% repeat rate** among night customers.
   - However, Night CM/order is **−₹21.52** excluding refunds and **−₹34.44** including refunds (vs. Day: **+₹97.17** excl. refunds, **+₹86.76** incl. refunds).
   - **City breakdown (excl. refunds):** Bengaluru **−₹1.77**, Mumbai **−₹9.41**, Gurugram **−₹50.65**, Hyderabad **−₹52.14**.

2. **Free Delivery Experiment Erodes Margin:**
   - Across 42,000 assigned users (SRM passed, `p = 0.3389`), Free Delivery lifted night order frequency by **+14.86%** (`0.6501 → 0.7467`), but waived delivery fees reduced margin per user without lifting AOV.

3. **Fixed Store Costs Drive the Loss in Low-Density Cities:**
   - At ₹2,300/store/night across 16 night-enabled stores (₹20,60,800 over 56 nights), Gurugram and Hyderabad average ~23 orders/store-night, making fixed store cost >₹100/order.

---

## Key Risks & Mitigation

| Risk | Mitigation |
| :--- | :--- |
| **Customer churn in Hyderabad & Gurugram** | Sunset 00:00–04:00 IST only; keep late-evening slots (22:00–24:00 IST) active. |
| **Refund drag in Bengaluru & Mumbai** | Audit top-refunded night SKUs and enforce cold-chain/seal checks. |
| **Volume drop after ending Free Delivery** | Set a 4-week trial target for Bengaluru (45+ orders/store-night) and Mumbai (40+). |
