# Use Cases and User Stories

## 1. System Actors
| Actor | Description |
|---|---|
| Patient | Books appointments, views own records, prescriptions and bills |
| Receptionist | Registers patients, manages appointments, records payments |
| Doctor | Views history, records diagnoses, writes prescriptions |
| Administrator | Manages users and doctors, views reports |
| Payment Service (external, simulated) | Confirms a payment |

## 2. Use Case Diagram
See `use-case-diagram.png` in this folder.

Use cases: Login, Register Patient, Search Patient, Book Appointment, Cancel Appointment, Record Diagnosis, Write Prescription, View Medical History, Generate Bill, Pay Bill, Manage Users, Manage Doctors.

## 3. Detailed Use Cases

### UC-01 Register Patient
- **Description:** A receptionist adds a new patient to the system.
- **Actors:** Receptionist
- **Related requirements:** FR-05, FR-06
- **Preconditions:** Receptionist is logged in.
- **Main success scenario:**
  1. Receptionist selects "Register Patient".
  2. System shows the registration form.
  3. Receptionist enters name, age, gender, phone and address.
  4. System validates the data.
  5. System generates a unique patient ID and saves the record.
  6. System shows a confirmation with the patient ID.
- **Alternative / exception flows:**
  - 4a. Required field missing or invalid: system shows an error and the receptionist corrects it.
  - 4b. Patient already exists (same name and phone): system warns and offers to open the existing record.
- **Postconditions:** The patient record is saved and searchable.

### UC-02 Book Appointment
- **Description:** A patient or receptionist books a time slot with a doctor.
- **Actors:** Receptionist, Patient
- **Related requirements:** FR-09, FR-10, FR-11
- **Preconditions:** User is logged in; the patient is registered.
- **Main success scenario:**
  1. User selects "Book Appointment".
  2. User chooses a doctor and a date.
  3. System shows the available time slots.
  4. User selects a slot and confirms.
  5. System checks the slot is still free.
  6. System saves the appointment and shows a confirmation.
- **Alternative / exception flows:**
  - 3a. No free slots: system suggests another date.
  - 5a. Slot taken meanwhile: system shows an error and returns to step 3.
- **Postconditions:** The appointment is saved and appears in the doctor's schedule.

### UC-03 Generate and Pay Bill
- **Description:** The system creates a bill for a visit, and the receptionist records payment.
- **Actors:** Receptionist, Payment Service (simulated)
- **Related requirements:** FR-19, FR-20
- **Preconditions:** The visit is completed; the receptionist is logged in.
- **Main success scenario:**
  1. Receptionist opens the patient's completed visit.
  2. System calculates the bill (consultation fee plus other charges).
  3. Receptionist reviews the bill and selects "Pay".
  4. System sends the payment to the simulated payment service.
  5. Payment service confirms success.
  6. System marks the bill as paid and shows a receipt.
- **Alternative / exception flows:**
  - 5a. Payment fails: system shows the error, and the bill stays unpaid.
  - 2a. Visit has no charges entered: system asks for the consultation fee first.
- **Postconditions:** The bill status is "Paid" and a receipt is available.

## 4. User Stories
| ID | User story | Acceptance criteria |
|---|---|---|
| US-01 | As a receptionist, I want to register a new patient quickly so that queues stay short. | Form saves with only required fields; a unique ID is shown; takes under 2 minutes. |
| US-02 | As a patient, I want to book an appointment online so that I don't need to queue. | Only free slots are shown; I receive a confirmation; double-booking is rejected. |
| US-03 | As a doctor, I want to see a patient's medical history so that I can diagnose accurately. | History is listed newest first; only visible to doctors. |
| US-04 | As a doctor, I want to write a prescription so that the patient has clear instructions. | Includes medicine, dosage and duration; linked to the visit. |
| US-05 | As a patient, I want to view my bills so that I know what I owe. | Shows amount and paid/unpaid status; only my bills are visible. |
| US-06 | As an administrator, I want to manage user accounts so that only authorised people have access. | I can create, edit and deactivate accounts. |