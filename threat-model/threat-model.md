# SmileCare Patient Portal — Security Threat Model

- **Project:** SmileCare Dental Clinic Patient Portal
- **Task:** 2 — Threat Model and Security Requirements
- **Methodology:** STRIDE
- **Application:** Flask, Flask-WTF, SQLite
- **Assessment type:** Source-code-based threat assessment
- **Environment:** Local educational demonstration application
- **Data classification:** Fictional demonstration data only
**Status:** Initial threat model

---

## 1. Purpose

This document identifies security threats affecting the SmileCare Patient Portal, describes the assets and trust boundaries involved, and defines security requirements for future development and CI enforcement.

The threat model is based on the application's current implementation, including:

- Flask authentication and session handling.
- Flask-WTF login and appointment forms.
- SQLite database storage.
- Patient dashboard and appointment functionality.
- Application configuration and sample-data generation.
- Existing security baseline tools.

The assessment uses STRIDE:

- **S — Spoofing:** Pretending to be another user or system.
- **T — Tampering:** Unauthorized modification of data or application state.
- **R — Repudiation:** Denying an action without sufficient evidence to establish accountability.
- **I — Information Disclosure:** Unauthorized access to confidential information.
- **D — Denial of Service:** Preventing legitimate users from accessing the application.
- **E — Elevation of Privilege:** Obtaining permissions beyond those legitimately assigned.

This is a source-code-based assessment. Potential attack scenarios are not presented as successfully exploited vulnerabilities.

## 2. Scope and assumptions

### 2.1 In scope

The assessment covers:

- Patient login and authentication.
- Password verification and password hashes.
- Flask signed session cookies.
- Patient dashboard and record access.
- Appointment submission and retrieval.
- CSRF protection.
- Input validation and SQL queries.
- SQLite database storage.
- Application secrets and configuration.
- Local application deployment assumptions.

### 2.2 Out of scope

The current application does not implement:

- Real patient accounts or real medical records.
- Online payment processing.
- Administrative or staff roles.
- External healthcare integrations.
- Email or SMS notifications.
- Production hosting infrastructure.
- A production reverse proxy or TLS termination configuration.

These features are not assumed to exist.

### 2.3 Important assumptions

1. All current patient records are fictional.
2. The published demonstration credentials are intentional and restricted to the educational application.
3. The application is intended for local demonstration, not production deployment.
4. The SQLite database is stored locally under `instance/`.
5. The Flask development configuration currently uses `SESSION_COOKIE_SECURE=False` because the application is demonstrated over local HTTP.
6. Production deployment would require additional controls, including HTTPS, secure cookie settings, access restrictions, monitoring, and operational security procedures.

## 3. Data Flow Diagram

The data flow diagram is maintained separately:

**File:** `data-flow-diagram.drawio`

Open it using diagrams.net:

https://app.diagrams.net/

### 3.1 Main components

| Component | Description |
|---|---|
| Patient | External user accessing the portal. |
| Web browser | Sends login and appointment requests and receives dashboard responses. |
| Flask application | Handles authentication, session management, authorization, forms, and application logic. |
| SQLite database | Stores fictional patient records, user credentials as password hashes, and appointment records. |
| Application configuration | Supplies the Flask secret key and session cookie settings. |

### 3.2 Main data flows

1. The patient accesses the application using a browser.
2. The browser submits login credentials and a CSRF token.
3. Flask retrieves the corresponding user record and verifies the submitted password against its stored hash.
4. After successful authentication, Flask clears the previous session and stores the authenticated `user_id` and `patient_id` in the session.
5. Flask returns a signed session cookie to the browser.
6. The browser sends the session cookie with subsequent requests.
7. Flask uses the authenticated patient's session identifier to retrieve the corresponding patient profile and appointments.
8. The patient submits an appointment request with the CSRF token and validated form fields.
9. Flask inserts the appointment into SQLite using a parameterized SQL statement.
10. Flask returns the appointment result to the browser.

The Flask default session is a signed client-side cookie. It is not a server-side session record stored in SQLite.

## 4. Assets and security importance

| ID | Asset | Location | Security importance |
|---|---|---|---|
| A-01 | Patient profile information | SQLite patients table | Confidentiality and integrity of names, email addresses, phone numbers, dates of birth, and dental notes. |
| A-02 | Appointment information | SQLite appointments table | Confidentiality and integrity of appointment dates, times, reasons, and status. |
| A-03 | User credentials | SQLite users table | Password hashes must remain protected against unauthorized access and offline password guessing. |
| A-04 | Demonstration credentials | README and sample-data generator | Public by design; must never be reused as production credentials. |
| A-05 | Session cookie | Patient browser | Must not be stolen, forged, or misused to impersonate another patient. |
| A-06 | Flask SECRET_KEY | Application environment | Protects the integrity of signed Flask session cookies. |
| A-07 | SQLite database file | `instance/smilecare.db` | Requires appropriate filesystem access restrictions and protection against unauthorized reading or modification. |
| A-08 | Application source and configuration | Project repository and deployment environment | Must not expose production secrets or insecure production settings. |

### 4.1 Highest-priority assets

For a future production deployment, the most important assets would be:

- Patient profile and dental information.
- Appointment history.
- Authentication credentials.
- Session integrity.
- Flask signing secret.
- Database integrity and availability.

Although the current application contains fictional records, the same design deployed with real patient information would require substantially stronger protection.

## 5. Trust boundaries

### TB-01 — Browser to Flask application

The patient browser is outside the application's trusted server environment.

Data crossing this boundary includes:

- Login usernames and passwords.
- CSRF tokens.
- Session cookies.
- Appointment form data.
- Patient dashboard responses.

**Security concerns:**

- Session cookie theft.
- Credential interception over unencrypted connections.
- Malicious or manipulated form submissions.
- Unauthorized requests from other websites.
- Browser-side compromise.

**Required protection:** HTTPS in production, secure session cookie configuration, CSRF protection, input validation, and authorization checks.

### TB-02 — Flask application to SQLite database

The Flask application accesses a local SQLite database.

Data crossing this boundary includes:

- Authentication queries.
- Password hashes.
- Patient profile information.
- Appointment records.
- Appointment creation and updates.

**Security concerns:**

- Unauthorized database file access.
- SQL injection.
- Unauthorized data modification.
- Database exposure through backups or host compromise.

**Required protection:** Parameterized SQL, filesystem permissions, controlled database access, secure backups, and appropriate deployment isolation.

### TB-03 — Application configuration boundary

The Flask application obtains its signing secret from the environment.

**Security concerns:**

- Accidental publication of the secret.
- Unauthorized access to deployment environment variables.
- Improper secret reuse or rotation.

**Required protection:** Environment-based secret management, restricted access, and secure production secret rotation.

## 6. STRIDE threat analysis

The following scenarios describe realistic potential attacks against the current application design. Each row identifies what the attacker would actually gain or accomplish.

| ID | STRIDE category | Threat scenario and attacker action | Attacker's concrete gain or outcome | Existing controls / gaps | Recommended mitigation |
|---|---|---|---|---|---|
| T-01 | Spoofing | An attacker uses the publicly documented demonstration username and shared demonstration password to authenticate as a fictional patient. | The attacker gains access to that demonstration account and can view its fictional profile and appointment history. | Credentials are intentionally published for this local educational application. They are not suitable for real accounts. | Keep demonstration credentials restricted to the fictional lab. Never use shared public credentials for production accounts. Create individual accounts with unique credentials. |
| T-02 | Spoofing | An attacker obtains a valid patient's session cookie through a compromised browser or an unencrypted network connection. | The attacker can impersonate that patient and access the patient profile and appointment history associated with the stolen session. | HttpOnly and SameSite=Lax are configured. Secure is currently False for local HTTP demonstration. | Use HTTPS in production and enable Secure cookies. Protect endpoints and browser environments. Consider server-side sessions and session expiry policies where appropriate. |
| T-03 | Spoofing (through session-cookie tampering) | An attacker obtains the Flask SECRET_KEY and creates a modified, validly signed session cookie containing another patient's session identifiers. | The attacker may impersonate another account and retrieve that patient's profile and appointment history. | The secret is loaded from an environment variable and is required at application startup. No committed production secret has been established by this assessment. | Keep the signing key confidential, generate a strong unique production key, restrict access, and rotate it after suspected compromise. |
| T-04 | Repudiation | A user or attacker operating through a compromised account submits an appointment request. The application stores the appointment without a durable audit record identifying the event and its actor. | The person responsible can dispute having submitted the appointment, while investigators lack a reliable application audit trail to establish the event's origin. | Appointment records are stored, but a separate durable security audit trail is not visible in the reviewed implementation. | Record authentication and appointment events with timestamps and appropriate actor identifiers. Protect audit records against unauthorized modification and avoid logging passwords, session cookies, or unnecessary clinical details. |
| T-05 | Information Disclosure | An attacker obtains a copy of the SQLite database through unauthorized filesystem access, exposed backups, or a compromised host. | The attacker can read fictional patient names, contact details, dates of birth, dental notes, appointment information, and stored password hashes. | The database is local and excluded from Git. Application-level parameterized SQL does not protect a database file from an attacker who can read it directly. | Restrict filesystem permissions, protect backups, isolate production storage, and consider encryption and key management appropriate to the deployment. |
| T-06 | Denial of Service | An attacker repeatedly submits requests to login or appointment endpoints without effective rate limiting. | The attacker may consume application, CPU, memory, or database resources and make legitimate users unable to log in or submit appointments. | No application-level rate limiting or login throttling is visible in the reviewed implementation. | Add per-account and per-IP rate controls, request limits, monitoring, and appropriate infrastructure-level protections. |
| T-07 | Tampering | An attacker attempts to manipulate login or appointment form values to inject SQL into database queries. | With the current parameterized queries, this attempt should not let the attacker alter query behaviour or read or modify records. If a future change introduces unsafe SQL construction, the attacker could potentially bypass intended query restrictions or modify database records. | Reviewed database queries use parameterized SQL statements. This reduces the identified SQL injection risk. | Preserve parameterized queries and add automated security tests and code-review checks to prevent unsafe SQL construction. |
| T-08 | Information Disclosure | An attacker attempts to inject HTML or JavaScript through values displayed on the patient dashboard or appointment pages. | With the current Jinja autoescaping, this attempt should render as text rather than execute script. If unsafe rendering is introduced, the attacker could potentially execute script in another patient's browser and act with that browser's access. | Standard Jinja template interpolation uses autoescaping. This reduces common reflected or stored HTML injection risks. | Preserve autoescaping, avoid unsafe rendering mechanisms, validate input, and add tests for untrusted content. Consider a Content Security Policy for production. |
| T-09 | Denial of Service | An attacker visits the application's GET logout route through a cross-site navigation. | The victim's current session may be cleared, forcing the patient to log in again and temporarily interrupting access. | Logout currently uses GET and does not require a CSRF-protected POST form. This is primarily a forced-logout availability issue, not unauthorized data modification. | Change logout to POST and require CSRF protection. |
| T-10 | Spoofing | An attacker repeatedly guesses passwords against a known demonstration or future production username. | If a valid password is guessed, the attacker gains access to the corresponding patient account and its profile and appointment history. | Password hashes are verified using Werkzeug. No login throttling or account lockout is visible in the reviewed implementation. | Add progressive login delays, rate limiting, monitoring, and appropriate protections against password guessing. |

### 6.1 Elevation of Privilege assessment

The current application has a patient-account model and does not implement separate administrator, staff, or other elevated roles.

Therefore, this assessment does not invent an administrative privilege-escalation scenario that is unsupported by the current design.

For future versions, if staff or administrator roles are introduced, role-based authorization must be enforced on the server for every privileged operation. A patient must never be able to obtain staff permissions by changing client-side values or request parameters.

### 6.2 Existing controls and their limitations

| Existing control | Security benefit | Limitation |
|---|---|---|
| Werkzeug password hashing and verification | Avoids storing passwords in plaintext. | Does not prevent password guessing or protect an exposed database from all offline attacks. |
| Parameterized SQL | Reduces SQL injection risk in reviewed queries. | Does not prevent unauthorized access to the database file. |
| Flask-WTF CSRF tokens | Protects the login and appointment forms against many cross-site request forgery attacks. | The GET logout route is not protected by a CSRF-validated POST operation. |
| Jinja autoescaping | Helps prevent common HTML and script injection through normal template interpolation. | Does not automatically protect unsafe rendering methods or all client-side code. |
| HttpOnly session cookie | Helps prevent JavaScript from directly reading the session cookie. | Does not prevent all forms of session theft or misuse. |
| SameSite=Lax | Restricts some cross-site cookie sending. | Is not a replacement for CSRF protection. |
| Environment-based SECRET_KEY | Avoids hardcoding the Flask signing secret in the application source. | Does not protect a secret that is exposed through the environment or deployment configuration. |
| Database excluded from Git | Prevents normal Git commits from including the local database file. | Does not protect local files, backups, or compromised hosts. |
| Debug mode disabled | Avoids enabling Flask's interactive debugger through the current application run configuration. | Does not replace production server hardening. |

## 7. Security requirements and CI enforcement

The following requirements define security expectations for future changes. Some can be checked automatically in CI, while others require application tests or deployment verification.

| Requirement ID | Security requirement | Proposed enforcement | Current status |
|---|---|---|---|
| SR-01 | Production secrets must not be committed to source control. | Gitleaks current repository and Git history scans. CI must fail on confirmed secret findings. | Environment-based SECRET_KEY is used. Public demo credentials are intentionally documented and are not production secrets. |
| SR-02 | Dependencies must be checked for known vulnerabilities. | Run pip-audit against the resolved dependency set and fail CI on applicable vulnerability findings. | pip-audit baseline completed with no known vulnerabilities at the time of the scan. |
| SR-03 | Flask debug mode must not be enabled in production. | Semgrep rule and configuration test checking for debug-enabled application execution. | Current app uses `debug=False`. |
| SR-04 | Database queries must use parameterized SQL. | Semgrep where suitable, automated tests, and secure code review. | Reviewed queries use parameterized SQL. |
| SR-05 | All state-changing browser form operations must have CSRF protection. | Flask-WTF configuration checks and integration tests for missing or invalid CSRF tokens. | Login and appointment forms include CSRF tokens. Logout currently uses GET and should be changed to POST. |
| SR-06 | Every patient record request must enforce server-side authorization. | Automated tests using separate patient accounts to verify one patient cannot access another patient's records. | Dashboard queries use the patient identifier held in the authenticated session. Additional cross-account tests should be maintained. |
| SR-07 | Production session cookies must use Secure, HttpOnly, and appropriate SameSite settings. | Automated configuration tests and deployment configuration review. | HttpOnly and SameSite=Lax are configured. Secure=False is retained for local HTTP demonstration. |
| SR-08 | All user-submitted data must be validated on the server. | Form validation tests, boundary-value tests, and allowlist checks for restricted choices. | WTForms validators and fixed appointment reason choices are implemented. |
| SR-09 | Authentication and sensitive endpoints must have appropriate rate limiting. | Integration tests and deployment configuration checks. | Not currently implemented in the reviewed application. |
| SR-10 | Security-relevant events must be auditable without recording secrets or unnecessary sensitive data. | Tests for audit event generation and manual review of log contents and access controls. | A separate durable security audit trail is not visible in the reviewed implementation. |
| SR-11 | Production database files and backups must have restricted access. | Deployment security checklist and filesystem permission review. | The local database is excluded from Git. Production storage protections are not implemented or verified. |
| SR-12 | Production traffic must be protected by HTTPS. | Deployment configuration verification and external HTTPS checks. | The current local demonstration uses HTTP. Production HTTPS is not configured by this application code. |

### 7.1 CI tool responsibilities

**Gitleaks**

- Scans source files and Git history for potential secrets.
- Should prevent accidental publication of real credentials.
- Does not determine whether a publicly documented fictional demonstration password is safe for production use.

**Semgrep**

- Performs static analysis for supported insecure coding patterns.
- Can detect selected patterns such as Flask debug mode.
- Does not prove that authorization, CSRF, or deployment configuration is correct.

**pip-audit**

- Checks resolved Python dependencies against known vulnerability information.
- Does not identify every possible application-level vulnerability.

**Automated application tests**

- Verify authentication and authorization behaviour.
- Verify CSRF enforcement.
- Test input validation and expected error handling.
- Verify security configuration values.

**Manual deployment review**

- Verifies HTTPS, production cookie settings, database permissions, secret management, logging, and infrastructure-level protections.

CI results must not be treated as proof that the entire application is secure.

## 8. Mitigation trade-offs

### 8.1 HTTPS and Secure session cookies

**Threats addressed:** T-02 and related browser-to-server interception risks.

**Proposed mitigation:**

- Deploy the application behind HTTPS.
- Enable `SESSION_COOKIE_SECURE=True`.
- Keep `SESSION_COOKIE_HTTPONLY=True`.
- Use an appropriate SameSite policy.

**Benefits:**

- Protects credentials and session cookies while transmitted over the network.
- Reduces the risk of network-based session interception.
- Establishes encrypted communication between the browser and the HTTPS endpoint.

**Trade-offs:**

- Requires TLS certificate management and renewal.
- Local development may require additional configuration for HTTPS testing.
- Reverse proxy and deployment settings must be configured correctly.

**Decision:** Retain the current local HTTP configuration for the educational demonstration, but require HTTPS and Secure cookies before any production deployment.

### 8.2 Login rate limiting

**Threats addressed:** T-06 and T-10.

**Proposed mitigation:**

- Apply progressive delays or rate limits to repeated login attempts.
- Use a combination of account-based and IP-based controls.
- Monitor repeated authentication failures.

**Benefits:**

- Makes automated password guessing more difficult.
- Helps reduce excessive request traffic.
- Provides useful signals for detecting suspicious activity.

**Trade-offs:**

- Strict account lockouts can allow attackers to deliberately deny legitimate users access.
- Shared networks may cause multiple legitimate users to appear under one IP address.
- Additional infrastructure or application logic is required.

**Decision:** Prefer progressive delays and carefully designed rate limits rather than indefinite account lockouts.

### 8.3 Durable security audit logging

**Threats addressed:** T-04.

**Proposed mitigation:**

- Record successful and failed authentication events.
- Record appointment creation events.
- Include timestamps and appropriate account identifiers.
- Restrict access to audit records.

**Benefits:**

- Improves accountability.
- Helps investigate suspicious activity.
- Makes it easier to reconstruct important application events.

**Trade-offs:**

- Logs require storage, retention, and access management.
- Excessive logging can expose sensitive information.
- Log integrity and monitoring require additional operational work.

**Decision:** Introduce structured security audit events while excluding passwords, session cookies, and unnecessary patient or clinical information.

### 8.4 Removing shared demonstration credentials from production

**Threat addressed:** T-01.

**Proposed mitigation:**

- Keep the shared password strictly limited to the local fictional demonstration.
- Use individual credentials for real accounts.
- Generate unique initial credentials or secure account activation flows.

**Benefits:**

- Prevents one shared password from granting access to multiple accounts.
- Reduces the impact of credential disclosure.
- Makes account activity easier to attribute.

**Trade-offs:**

- Individual account provisioning requires additional implementation.
- Account activation and password reset workflows increase development complexity.
- Demonstration setup becomes slightly less convenient.

**Decision:** Preserve the documented fictional demonstration credentials for this educational project only. Never reuse them in production.

## 9. Risk prioritization

The following priorities are proposed for a future production version. They are not claims of confirmed exploitation.

| Threat ID | Priority | Reason |
|---|---|---|
| T-02 | High | A stolen valid session could allow patient impersonation. |
| T-03 | High | Exposure of the Flask signing secret could allow forged session cookies. |
| T-05 | High | Database exposure could disclose patient information and password hashes. |
| T-01 | Low for current demo / unacceptable for production | Public credentials are intentional in the fictional local lab but unsuitable for real patient accounts. |
| T-10 | Medium | Lack of login throttling could facilitate password guessing. |
| T-06 | Medium | Lack of rate limiting may allow resource exhaustion. |
| T-04 | Medium | Missing audit records weaken accountability and incident investigation. |
| T-09 | Low | GET logout can cause forced logout but does not itself grant access to another account. |
| T-07 | Reduced by existing control | Reviewed SQL statements use parameterized queries. |
| T-08 | Reduced by existing control | Standard Jinja template interpolation uses autoescaping. |

Priorities should be reassessed when deployment architecture, data sensitivity, user roles, or application functionality changes.

## 10. Recommended implementation order

The following actions should be considered before a production deployment:

1. Deploy behind HTTPS and enable Secure session cookies.
2. Protect production signing secrets and establish rotation procedures.
3. Add login rate limiting and monitoring.
4. Change logout from GET to a CSRF-protected POST operation.
5. Add tests proving patients cannot access other patients' records.
6. Introduce structured security audit logging.
7. Restrict database and backup access.
8. Establish production account provisioning and credential policies.
9. Add security configuration tests to CI.
10. Review the threat model whenever significant application functionality changes.

These are recommendations arising from the threat assessment. They are not represented as already implemented.

## 11. Assessment limitations

This document is based on the reviewed application source code, templates, configuration, and project documentation.

It does not establish that:

- A listed attack has been successfully executed.
- A production infrastructure has been assessed.
- A penetration test has been performed.
- The application is ready for real patient information.
- Static analysis alone can establish application security.

The current application is a fictional educational demonstration and should not be deployed as a production healthcare portal without further security engineering and assessment.

## 12. References

- SmileCare Patient Portal source code and templates.
- Flask documentation: https://flask.palletsprojects.com/
- Flask-WTF documentation: https://flask-wtf.readthedocs.io/
- OWASP Threat Modeling: https://owasp.org/www-community/Threat_Modeling
- OWASP Application Security Verification Standard: https://owasp.org/www-project-application-security-verification-standard/
- STRIDE threat modeling methodology.

---

- **Document owner:** SmileCare Patient Portal Security Development Programme
- **Assessment methodology:** STRIDE
- **Associated diagram:** `data-flow-diagram.drawio`
- **Document status:** Initial Task 2 threat model
