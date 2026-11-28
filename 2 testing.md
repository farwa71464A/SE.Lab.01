# Campus Lost & Found – Software Testing

## Software Testing Objectives
To verify that all major features of the Campus Lost & Found System work correctly.

## Test Cases

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| T01 | Student Registration | Account is created successfully | Account created | Passed |
| T02 | Student Login | Student logs in successfully | Login successful | Passed |
| T03 | Lost Item Report | Lost item report is submitted | Report submitted | Passed |
| T04 | Found Item Report | Found item report is submitted | Report submitted | Passed |
| T05 | Item Matching | System detects possible matching items | Match detected | Passed |
| T06 | Notifications | Both students receive notifications | Notifications received | Passed |
| T07 | Admin Login | Admin dashboard opens successfully | Dashboard opened | Passed |
| T08 | View Reports | Admin can view student reports | Reports displayed | Passed |

## Security Testing

| Test ID | Security Test | Purpose | Status |
|---|---|---|---|
| S01 | Authentication | Check login protection | To Be Tested |
| S02 | Authorization | Check student and admin permissions | To Be Tested |
| S03 | Input Validation | Check invalid and empty inputs | To Be Tested |
| S04 | Session Management | Check access after logout | To Be Tested |
| S05 | SQL Injection | Review parameterized SQL queries | Not Fully Tested |

## Testing Method
Manual testing was performed using student and admin accounts.

## Conclusion
The main functional features passed the manual tests performed. Further security testing is recommended to improve application safety and reliability.
