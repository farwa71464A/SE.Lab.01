# Campus Lost & Found – Software Testing

## 1. Introduction
Software testing is performed to ensure that the Campus Lost & Found System works correctly and meets its requirements.

## 2. Functional Testing

| Test ID | Test Case | Expected Result | Status |

| T01 | Student Registration | Student account is created successfully. | Passed |
| T02 | Student Login | Student logs in successfully. | Passed |
| T03 | Lost Item Submission | Lost item report is submitted successfully. | Passed |
| T04 | Found Item Submission | Found item report is submitted successfully. | Passed |
| T05 | Item Matching | System detects possible matching items. | Passed |
| T06 | Notifications | Both students receive match notifications. | Passed |
| T07 | Admin Login | Admin accesses the dashboard successfully. | Passed |
| T08 | View Reports | Admin can view submitted reports. | Passed |

## 3. Security Testing

The following security areas are identified for testing:

- Authentication: Check login protection.
- Authorization: Check student and admin access permissions.
- Input Validation: Check required form fields.
- Session Management: Check access after logout.
- SQL Injection: Review the use of parameterized SQL queries.

**Note:** Comprehensive security testing has not yet been performed.

## 4. Testing Method
Manual testing was performed by using student and admin accounts and checking the main application features.

## 5. Conclusion
The main functional features of the Campus Lost & Found System passed the manual tests performed. Additional security and usability testing is recommended.
