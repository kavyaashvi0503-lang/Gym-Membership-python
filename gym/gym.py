
import os
from datetime import date, timedelta
from calendar import monthrange

# All files are stored beside this Python program
BASE = os.path.dirname(os.path.abspath(__file__))

MEMBERS = os.path.join(BASE, "members.txt")
PAYMENTS = os.path.join(BASE, "payments.txt")
CHECKINS = os.path.join(BASE, "checkins.txt")

PLANS = {
    "Monthly": (1, 1200),
    "Quarterly": (3, 3300),
    "Half-yearly": (6, 6000),
    "Annual": (12, 10800)
}

# Create files automatically
for file in [MEMBERS, PAYMENTS, CHECKINS]:
    with open(file, "a", encoding="utf-8"):
        pass


def read(file):
    with open(file, "r", encoding="utf-8") as f:
        return [x.strip().split("|") for x in f if x.strip()]


def save(file, data):
    with open(file, "w", encoding="utf-8") as f:
        for row in data:
            f.write("|".join(map(str, row)) + "\n")


def add_months(d, n):
    m = d.month - 1 + n
    y = d.year + m // 12
    m = m % 12 + 1
    return date(y, m, min(d.day, monthrange(y, m)[1]))


def register():
    members = read(MEMBERS)

    name = input("Enter name: ").strip()
    phone = input("Enter phone: ").strip()

    print("Plans:", ", ".join(PLANS))
    plan = input("Enter plan: ").strip().lower()

    plan_dict = {p.lower(): p for p in PLANS}

    if plan not in plan_dict:
        print("Invalid plan!")
        return

    plan = plan_dict[plan]

    ids = [
        int(m[0][1:]) for m in members
        if len(m) > 0 and m[0].startswith("G")
        and m[0][1:].isdigit()
    ]

    mid = f"G{max(ids, default=0) + 1:04d}"

    today = date.today()
    expiry = add_months(today, PLANS[plan][0])

    members.append([
        mid, name, phone, plan, str(today), str(expiry)
    ])

    try:
        save(MEMBERS, members)

        with open(PAYMENTS, "a", encoding="utf-8") as f:
            f.write(f"{mid}|{today}|{PLANS[plan][1]}\n")

        print("\nREGISTRATION SUCCESSFUL!")
        print("Member ID:", mid)
        print("Expiry:", expiry)
        print("Member data saved in:", MEMBERS)

    except OSError as e:
        print("File saving error:", e)


def view():
    members = read(MEMBERS)

    if not members:
        print("No members found!")
        return

    for m in members:
        print(" | ".join(m))


def update():
    members = read(MEMBERS)
    mid = input("Enter Member ID: ").strip()

    for m in members:
        if m[0] == mid:
            m[1] = input("New name: ").strip()
            m[2] = input("New phone: ").strip()
            save(MEMBERS, members)
            print("Updated successfully!")
            return

    print("Member not found!")


def delete():
    members = read(MEMBERS)
    mid = input("Enter Member ID: ").strip()

    if not any(m[0] == mid for m in members):
        print("Member not found!")
        return

    save(MEMBERS, [m for m in members if m[0] != mid])
    print("Deleted successfully!")


def renew():
    members = read(MEMBERS)
    mid = input("Enter Member ID: ").strip()

    for m in members:
        if m[0] == mid:
            plan = input("Enter new plan: ").strip().lower()
            plan_dict = {p.lower(): p for p in PLANS}

            if plan not in plan_dict:
                print("Invalid plan!")
                return

            plan = plan_dict[plan]
            today = date.today()
            old = date.fromisoformat(m[5])
            expiry = add_months(max(today, old), PLANS[plan][0])

            m[3] = plan
            m[5] = str(expiry)
            save(MEMBERS, members)

            with open(PAYMENTS, "a", encoding="utf-8") as f:
                f.write(f"{mid}|{today}|{PLANS[plan][1]}\n")

            print("Renewal successful!")
            return

    print("Member not found!")


def checkin():
    mid = input("Enter Member ID: ").strip()
    today = date.today()

    for m in read(MEMBERS):
        if m[0] == mid:
            if date.fromisoformat(m[5]) < today:
                print("Membership expired!")
                return

            with open(CHECKINS, "a", encoding="utf-8") as f:
                f.write(f"{mid}|{today}\n")

            print("Check-in successful!")
            return

    print("Member not found!")


def reports():
    today = date.today()
    members = read(MEMBERS)

    print("\n--- EXPIRED MEMBERS ---")
    for m in members:
        if date.fromisoformat(m[5]) < today:
            print(m[0], m[1], m[5])

    print("\n--- EXPIRING WITHIN 7 DAYS ---")
    for m in members:
        exp = date.fromisoformat(m[5])
        if today <= exp <= today + timedelta(days=7):
            print(m[0], m[1], m[5])

    print("\n--- ACTIVE MEMBERS PER PLAN ---")
    for p in PLANS:
        count = sum(
            m[3] == p and date.fromisoformat(m[5]) >= today
            for m in members
        )
        print(p, ":", count)

    print("\n--- MONTHLY REVENUE ---")
    revenue = {}
    for p in read(PAYMENTS):
        month = p[1][:7]
        revenue[month] = revenue.get(month, 0) + int(p[2])

    for month, amount in sorted(revenue.items()):
        print(month, "Rs.", amount)

    month = input("Enter month (YYYY-MM): ").strip()
    visits = {}

    for c in read(CHECKINS):
        if c[1][:7] == month:
            visits[c[0]] = visits.get(c[0], 0) + 1

    print("\n--- MONTHLY CHECK-IN COUNT ---")
    for m in members:
        print(m[0], m[1], ":", visits.get(m[0], 0))


# MAIN MENU
while True:
    print("""
===== GYM MEMBERSHIP MANAGER =====
1. Register Member
2. View Members
3. Update Member
4. Delete Member
5. Renew Membership
6. Daily Check-in
7. Reports
8. Exit
""")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        register()
    elif choice == "2":
        view()
    elif choice == "3":
        update()
    elif choice == "4":
        delete()
    elif choice == "5":
        renew()
    elif choice == "6":
        checkin()
    elif choice == "7":
        reports()
    elif choice == "8":
        print("Thank you!")
        break
    else:
        print("Invalid choice!")
