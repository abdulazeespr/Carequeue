# CareQueue: Product Requirements (demo MVP)

## Problem
Patients phone or queue at the hospital to learn which doctor is in and to get a token.

## Goal
A patient can sign in, find an available doctor, book, and see the token number by chatting,
in under 2 minutes.

## Roles
- **Patient (`user`)**: signs in with name and phone, chats, books.
- **Admin (`admin`)**: signs in with phone and password, manages doctors and schedules.

## Patient stories
1. I enter name and phone and I am signed in (new numbers are registered).
2. I ask "which doctors are available today / tomorrow?" or "is there a skin doctor on Friday?"
3. I say "book Dr. X", check the details, press Confirm, and get my token number.
4. I ask "what is my token number?"
5. I cancel a booking.

## Admin stories
1. Add, edit and deactivate doctors (name, specialty, fee).
2. Set a weekly schedule per doctor (day, start, end, maximum tokens).
3. Cancel one date (doctor on leave).
4. See bookings by date and doctor; mark completed or cancelled.

## Screens
| Screen | Who |
|---|---|
| Login (name, phone) | Patient |
| Chat, with confirm card and "My bookings" panel | Patient |
| Admin login | Admin |
| Doctors, Schedules, Bookings | Admin |

## Success measures
- At least 90% of test conversations finish the task correctly.
- Zero duplicate or over-limit tokens.
- First words of a reply appear within 3 seconds in most requests.

## Not in the MVP
SMS or OTP of any kind, payments, WhatsApp reminders, multiple hospitals, doctor login, live queue
display, voice, other languages, medical records, symptom diagnosis.
