"""Verified content for the Berlin step catalogue.

Every step was checked against its official source on LAST_VERIFIED.
Amounts and procedures change; the admin updates them in the Django admin
and moves ``last_verified`` forward (risk R1, NF5).
"""

from datetime import date

LAST_VERIFIED = date(2026, 12, 15)

AUTHORITIES = {
    "landlord": ("Your landlord (Wohnungsgeber)", ""),
    "buergeramt": ("Bürgeramt (citizens' office)", "https://service.berlin.de/standorte/buergeraemter/"),
    "bzst": ("Bundeszentralamt für Steuern (BZSt)", "https://www.bzst.de"),
    "krankenkasse": ("Statutory health insurer (Krankenkasse)", ""),
    "university": ("Your university's student office", ""),
    "bank": ("A bank of your choice", ""),
    "beitragsservice": ("ARD ZDF Deutschlandradio Beitragsservice", "https://www.rundfunkbeitrag.de"),
    "lea": ("Landesamt für Einwanderung (LEA)", "https://www.berlin.de/einwanderung/"),
    "blocked_provider": ("Your blocked account provider", ""),
    "drv": ("Deutsche Rentenversicherung (via your employer)", "https://www.deutsche-rentenversicherung.de"),
    "employer": ("Your employer", ""),
    "labo": ("Driving licence authority (LABO / Bürgeramt)", "https://www.berlin.de/labo/"),
}

# Each entry: slug, title, summary, description, authority, cost, rules, deadline, source, documents, tips
STEPS = [
    {
        "slug": "book-buergeramt-appointment",
        "title": "Book an appointment at a Bürgeramt",
        "summary": "In-person registration needs an appointment, and free slots can take time to find.",
        "description": (
            "Registering your address in person is only possible with an appointment. Any Berlin Bürgeramt can "
            "register you, so book the first free slot at any location. You can book before you move in, as long "
            "as the appointment is after your move-in date."
        ),
        "authority": "buergeramt",
        "cost": "Free",
        "tips": "New slots are released regularly; check the booking page at different times of the day.",
        "position": 10,
        "anchor": "move_in",
        "offset": 0,
        "kind": "recommended",
        "deadline_note": "Book on or before your move-in day so the appointment falls within the 14-day limit.",
        "source": "https://service.berlin.de/dienstleistung/120686/",
        "documents": [],
    },
    {
        "slug": "wohnungsgeberbestaetigung",
        "title": "Get the landlord's move-in confirmation (Wohnungsgeberbestätigung)",
        "summary": "The signed confirmation from your landlord is required for the Anmeldung.",
        "description": (
            "Your landlord (or main tenant, if you sublet) must confirm in writing and with a signature that you "
            "moved in. The law gives the landlord two weeks after your move-in. A rental contract does not "
            "replace this confirmation."
        ),
        "authority": "landlord",
        "cost": "Free",
        "tips": "Ask for it when you sign the contract, so you have it before your Bürgeramt appointment.",
        "position": 20,
        "anchor": "move_in",
        "offset": 7,
        "kind": "recommended",
        "deadline_note": "Recommended within one week, so you have it in time for the Anmeldung.",
        "source": "https://service.berlin.de/dienstleistung/120686/",
        "documents": [
            ("Wohnungsgeberbestätigung form, signed by the landlord", "Official form is linked on the source page."),
        ],
    },
    {
        "slug": "anmeldung",
        "title": "Register your address (Anmeldung)",
        "summary": "Register your new main residence at a Bürgeramt within 14 days of moving in.",
        "description": (
            "Go to your appointment with the documents below. You receive the registration certificate "
            "(Meldebestätigung) on the spot. Many later steps need it, for example the residence permit and the "
            "tax ID, so keep it safe."
        ),
        "authority": "buergeramt",
        "cost": "Free",
        "tips": "Online registration only works with a German or EU ID card with online function, not with a passport.",
        "position": 30,
        "depends_on": ["book-buergeramt-appointment", "wohnungsgeberbestaetigung"],
        "anchor": "move_in",
        "offset": 14,
        "kind": "legal",
        "deadline_note": "Legal deadline: 14 days after moving in.",
        "source": "https://service.berlin.de/dienstleistung/120686/",
        "documents": [
            ("Passport or national ID card", ""),
            ("Registration form (Anmeldung bei der Meldebehörde)", "Filled in and signed."),
            ("Wohnungsgeberbestätigung", "From the previous step."),
            ("Birth or marriage certificate", "Only if the office asks for it at your first registration in Berlin."),
        ],
    },
    {
        "slug": "health-insurance",
        "title": "Get German health insurance",
        "summary": "Health insurance is mandatory and needed for enrolment, work and the residence permit.",
        "description": (
            "Choose a statutory health insurer (Krankenkasse) or, if you are exempt, a suitable private policy. "
            "A foreign travel insurance is usually not enough for a residence permit. Employees are registered by "
            "their employer once they name their insurer."
        ),
        "authority": "krankenkasse",
        "cost": "Monthly contribution, depends on insurer and status",
        "tips": "Students under 30 usually pay the reduced student rate in statutory insurance.",
        "position": 40,
        "anchor": "arrival",
        "offset": 14,
        "kind": "recommended",
        "deadline_note": "Recommended within two weeks of arrival.",
        "source": "https://www.berlin.de/einwanderung/_assets/merkblatt_zur_krankenversicherung.pdf",
        "documents": [
            ("Passport", ""),
            ("Admission letter or employment contract", "Shows the insurer your status."),
        ],
    },
    {
        "slug": "university-enrolment",
        "title": "Complete your university enrolment (Immatrikulation)",
        "summary": "Your insurer must send the electronic M10 notification before the university can enrol you.",
        "description": (
            "Ask your health insurer to send the electronic insurance notification (M10) to your university, "
            "using the university's sender number. Then finish the enrolment with the documents below. Without "
            "the notification the enrolment cannot be completed."
        ),
        "authority": "university",
        "cost": "Semester fee set by your university",
        "tips": "The enrolment certificate is accepted by the LEA as proof of study.",
        "position": 50,
        "purpose": "study",
        "depends_on": ["health-insurance"],
        "anchor": "arrival",
        "offset": 21,
        "kind": "recommended",
        "deadline_note": "Recommended within three weeks of arrival; check your university's own deadline.",
        "source": "https://www.fu-berlin.de/studium/studieren/krankenversicherung.html",
        "documents": [
            ("Admission letter", ""),
            ("Passport", ""),
            ("Electronic M10 notification from your health insurer", "Sent directly by the insurer."),
            ("Proof of payment of the semester fee", ""),
        ],
    },
    {
        "slug": "bank-account",
        "title": "Open a bank account (Girokonto)",
        "summary": "Needed for rent, salary, the blocked account payout and the broadcasting fee.",
        "description": (
            "Everyone who lives legally in the EU has a right to a basic payment account (Basiskonto). "
            "Compare fees before you choose; many online banks open accounts within days."
        ),
        "authority": "bank",
        "cost": "Depends on the bank",
        "tips": "If a bank refuses you, ask explicitly for a Basiskonto.",
        "position": 60,
        "anchor": "arrival",
        "offset": 14,
        "kind": "recommended",
        "deadline_note": "Recommended within two weeks of arrival.",
        "source": "https://www.bundesregierung.de/breg-de/aktuelles/basiskonto-faq-1769190",
        "documents": [
            ("Passport or national ID card", ""),
            ("Registration certificate (Meldebestätigung)", "Some banks ask for it; online banks often do not."),
        ],
    },
    {
        "slug": "tax-id",
        "title": "Receive your tax ID (Steuer-ID)",
        "summary": "Sent automatically by post after your first Anmeldung; request it if it does not arrive.",
        "description": (
            "After your first registration the Bürgeramt passes your data to the Federal Central Tax Office, which "
            "sends your 11-digit tax ID by post to your registered address. Employers need it for your payslip. "
            "If you have not received it within three months, request it with the BZSt online form."
        ),
        "authority": "bzst",
        "cost": "Free",
        "tips": "Put your name on your letterbox so the letter reaches you.",
        "position": 70,
        "depends_on": ["anmeldung"],
        "anchor": "move_in",
        "offset": 104,
        "kind": "recommended",
        "deadline_note": "If it has not arrived about three months after your Anmeldung, request it from the BZSt.",
        "source": "https://service.berlin.de/dienstleistung/329123/",
        "documents": [],
    },
    {
        "slug": "rundfunkbeitrag",
        "title": "Register for the broadcasting fee (Rundfunkbeitrag)",
        "summary": "One person per flat pays 18.36 euros a month; register if nobody in your flat does yet.",
        "description": (
            "The fee is charged per flat, not per person. If a flatmate already pays for your flat, you do not "
            "register yourself. Otherwise register online with the Beitragsservice from the month you move in. "
            "Exemptions exist for some benefit recipients."
        ),
        "authority": "beitragsservice",
        "cost": "18.36 euros per month per flat",
        "tips": "In a shared flat, agree who registers and share the cost.",
        "position": 80,
        "anchor": "move_in",
        "offset": 30,
        "kind": "recommended",
        "deadline_note": "Recommended within a month; the fee is due from the month you move in.",
        "source": "https://www.rundfunkbeitrag.de/buergerinnen-und-buerger/formulare/anmelden",
        "documents": [],
    },
    {
        "slug": "residence-permit-study",
        "title": "Apply for your residence permit for study",
        "summary": "Apply online at the LEA before your national visa expires.",
        "description": (
            "Submit the online application 'Aufenthaltserlaubnis zu Sprach- und Studienzwecken' and pay the fee. "
            "The confirmation PDF shows that your current permit stays valid while the LEA decides. You need a main "
            "residence in Berlin, German health insurance and proof of funds. The LEA invites you by email."
        ),
        "authority": "lea",
        "cost": "100 euros for an electronic residence permit (first issue)",
        "tips": "Check your spam folder: the LEA contacts applicants by email.",
        "position": 90,
        "citizenship": "non_eu",
        "purpose": "study",
        "depends_on": ["anmeldung", "health-insurance"],
        "anchor": "visa_expiry",
        "offset": -42,
        "kind": "recommended",
        "deadline_note": "Apply well before your visa ends; the app suggests six weeks ahead.",
        "source": "https://service.berlin.de/dienstleistung/305244/",
        "documents": [
            ("Colour copies of your passport data pages, visa and entry stamp", ""),
            ("Proof of health insurance", "Copy of your insurance card or a current confirmation."),
            ("Registration certificate (Meldebestätigung)", ""),
            ("Proof of funds, e.g. blocked account confirmation", ""),
            ("Admission letter or enrolment certificate", ""),
        ],
    },
    {
        "slug": "residence-permit-work",
        "title": "Apply for your residence permit for employment",
        "summary": "Apply at the LEA with your employment contract before your national visa expires.",
        "description": (
            "Non-EU employees need a residence permit for their job, for example the EU Blue Card or a permit for "
            "skilled workers. The application is submitted online to the LEA, which checks the documents and then "
            "contacts you by email."
        ),
        "authority": "lea",
        "cost": "Depends on the permit type; see the official page",
        "tips": "Large employers often have a relocation service that helps with this application.",
        "position": 90,
        "citizenship": "non_eu",
        "purpose": "work",
        "depends_on": ["anmeldung", "health-insurance"],
        "anchor": "visa_expiry",
        "offset": -42,
        "kind": "recommended",
        "deadline_note": "Apply well before your visa ends; the app suggests six weeks ahead.",
        "source": "https://www.berlin.de/einwanderung/aufenthalt/befristet/",
        "documents": [
            ("Passport and current visa", ""),
            ("Employment contract", ""),
            ("Proof of health insurance", ""),
            ("Registration certificate (Meldebestätigung)", ""),
        ],
    },
    {
        "slug": "blocked-account-payout",
        "title": "Activate the monthly payout of your blocked account",
        "summary": "Link your German bank account so the monthly amount (992 euros for students) is paid out.",
        "description": (
            "A blocked account (Sperrkonto) only releases a fixed amount each month. After arrival, give your "
            "provider your German bank details and confirm your address so the payouts start."
        ),
        "authority": "blocked_provider",
        "cost": "Provider fees, see your contract",
        "tips": "Payouts usually start in the month after activation, so plan your first rent payment.",
        "position": 95,
        "citizenship": "non_eu",
        "purpose": "study",
        "flag": "has_blocked_account",
        "depends_on": ["bank-account"],
        "anchor": "arrival",
        "offset": 21,
        "kind": "recommended",
        "deadline_note": "Recommended within three weeks of arrival.",
        "source": "https://www.auswaertiges-amt.de/en/sperrkonto/388600",
        "documents": [
            ("German bank account details (IBAN)", ""),
            ("Registration certificate (Meldebestätigung)", "Some providers ask for it."),
        ],
    },
    {
        "slug": "social-insurance-number",
        "title": "Get your social insurance number",
        "summary": "Issued automatically when your employer registers you for the first time.",
        "description": (
            "At your first job in Germany the employer registers you with your health insurer, and the pension "
            "insurance then sends your social insurance number (Versicherungsnummernachweis) by post, free of "
            "charge. You only have to name your health insurer to your employer."
        ),
        "authority": "drv",
        "cost": "Free",
        "tips": "Services that charge a fee for this number are not needed.",
        "position": 100,
        "purpose": "work",
        "depends_on": ["health-insurance"],
        "anchor": "arrival",
        "offset": 30,
        "kind": "recommended",
        "deadline_note": "Usually arrives a few weeks after your job starts.",
        "source": "https://www.deutsche-rentenversicherung.de/DRV/DE/Rente/Allgemeine-Informationen/Sozialversicherungsausweis.html",
        "documents": [],
    },
    {
        "slug": "employer-data",
        "title": "Give your employer your payroll data",
        "summary": "Tax ID, bank account and health insurer, so your first salary is paid correctly.",
        "description": (
            "Without your tax ID the employer must apply the highest tax class. Send the tax ID, your IBAN and "
            "the name of your health insurer to HR as soon as you have them."
        ),
        "authority": "employer",
        "cost": "Free",
        "tips": "Ask HR for the payroll cut-off date of your first month.",
        "position": 110,
        "purpose": "work",
        "depends_on": ["tax-id", "bank-account", "health-insurance"],
        "anchor": "none",
        "offset": 0,
        "kind": "recommended",
        "deadline_note": "",
        "source": "https://www.deutsche-rentenversicherung.de/DRV/DE/Rente/Allgemeine-Informationen/Sozialversicherungsausweis.html",
        "documents": [
            ("Tax ID letter", ""),
            ("IBAN of your bank account", ""),
            ("Name of your health insurer", ""),
        ],
    },
    {
        "slug": "driving-licence",
        "title": "Exchange your non-EU driving licence",
        "summary": "A non-EU licence is valid for six months after you register; exchange it in time.",
        "description": (
            "Once you register your main residence in Germany, you may drive with a non-EU licence for six more "
            "months. This period cannot be extended. Apply for the exchange early, because the authority may "
            "require a translation and, for some countries, a test."
        ),
        "authority": "labo",
        "cost": "37.50 euros without a test",
        "tips": "Without the original licence you cannot apply, so do not send it home.",
        "position": 120,
        "citizenship": "non_eu",
        "flag": "has_foreign_licence",
        "depends_on": ["anmeldung"],
        "anchor": "move_in",
        "offset": 180,
        "kind": "legal",
        "deadline_note": "Legal limit: six months after registering your main residence (counted here from move-in).",
        "source": "https://service.berlin.de/dienstleistung/327537/",
        "documents": [
            ("Original foreign driving licence", ""),
            ("Translation, if the licence is not in German or English", ""),
            ("Biometric passport photo", ""),
            ("Certificate of a first-aid course", ""),
            ("Registration certificate (Meldebestätigung)", ""),
        ],
    },
]
