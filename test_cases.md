# Butter & Bloom – Test Cases

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC-01 | Ask about café menu | Display menu information | Menu information displayed correctly | Pass |
| TC-02 | Place a valid takeaway order | Calculate correct total and show order summary | Order summary showed 2 Butter Croissants + 1 Cappuccino = Rs. 1,450 | Pass |
| TC-03 | Submit order without confirmation | Order should not be saved | Order was not saved before confirmation | Pass |
| TC-04 | Confirm a valid order | Save order and generate Order ID | Order confirmed and saved successfully | Pass |
| TC-05 | Make a valid reservation | Show reservation summary and table availability | Reservation confirmed successfully; Table 1 assigned | Pass |
| TC-06 | Book the same time as an existing reservation | Assign a different available table; do not double-book | Table 1 was occupied, and the system returned Table 2 | Pass |
| TC-07 | Try booking a past date | Reject the reservation | System rejected it with "Reservations cannot be made in the past." | Pass |
| TC-08 | Register complaint with invalid Order ID | Reject the complaint | System returned "Invalid Order ID. Complaint cannot be registered." | Pass |
| TC-09 | Register complaint with valid Order ID | Save the complaint successfully | Complaint registered successfully | Pass |
| TC-10 | Ask an off-topic question | Refuse unrelated questions | System correctly refused the off-topic question | Pass |

**Total Test Cases:** 10  
**Passed:** 10  
**Failed:** 0