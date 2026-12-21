
from datetime import date, timedelta
from calendar import monthrange
import os

PLANS = {
    "Monthly": (1, 1200),
    "Quarterly": (3, 3300),
    "Half-yearly": (6, 6000),
    "Annual": (12, 10800)
}

for file in ["members.txt", "payments.txt", "checkins.txt"]:
    if not os.path.exists(file):
        open(file, "w").close()


def read(file):
    with open(file, "r") as f:
        return [x.strip().split("|") for x in f if x.strip()]


def save(file, data):
    with open(file, "w") as f:
        for row in data:
            f.write("|".join(row) + "\n")


def add_months(d, n):
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return date(y, m, min(d.day, monthrange(y, m)[1]))


def register():
    members = read("members.txt")
    name = input("Name: ")
    phone = input("Phone: ")
    plan = input("Plan: ")

    if plan not in PLANS:
        print("Invalid plan!")
        return

    mid = f"G{max([int(x[0][1:]) for x in members], default=0)+1:04d}"
    today = date.today()
    expiry = add_months(today, PLANS[plan][0])

    members.append([mid, name, phone, plan,
                    today.isoformat(), expiry.isoformat()])
    save("members.txt", members)

    with open("payments.txt", "a") as f:
        f.write(f"{mid}|{today}|{PLANS[plan][1]}\n")

    print("Registered successfully!")
    print("Member ID:", mid, "Expiry:", expiry)


def view():
    for m in read("members.txt"):
        print(" | ".join(m))


def update():
    members = read("members.txt")
    mid = input("Member ID: ")

    for m in members:
        if m[0] == mid:
            m[1] = input("New name: ")
            m[2] = input("New phone: ")
            save("members.txt", members)
            print("Updated successfully!")
            return

    print("Member not found!")


def delete():
    members = read("members.txt")
    mid = input("Member ID: ")

    if not any(m[0] == mid for m in members):
        print("Member not found!")
        return

    save("members.txt", [m for m in members if m[0] != mid])
    print("Member deleted successfully!")


def renew():
    members = read("members.txt")
    mid = input("Member ID: ")

    for m in members:
        if m[0] == mid:
            plan = input("New plan: ")

            if plan not in PLANS:
                print("Invalid plan!")
                return

            today = date.today()
            old = date.fromisoformat(m[5])
            expiry = add_months(max(old, today), PLANS[plan][0])

            m[3] = plan
            m[5] = expiry.isoformat()
            save("members.txt", members)

            with open("payments.txt", "a") as f:
                f.write(f"{mid}|{today}|{PLANS[plan][1]}\n")

            print("Renewed successfully!")
            print("New expiry:", expiry)
            return

    print("Member not found!")


def checkin():
    mid = input("Member ID: ")
    today = date.today()

    for m in read("members.txt"):
        if m[0] == mid:
            if date.fromisoformat(m[5]) < today:
                print("Membership expired!")
                return

            with open("checkins.txt", "a") as f:
                f.write(f"{mid}|{today}\n")

            print("Check-in successful!")
            return

    print("Member not found!")


def reports():
    today = date.today()
    members = read("members.txt")

    print("\n--- Expired Members ---")
    for m in members:
        if date.fromisoformat(m[5]) < today:
            print(m[0], m[1], m[5])

    print("\n--- Expiring Within 7 Days ---")
    for m in members:
        exp = date.fromisoformat(m[5])
        if today <= exp <= today + timedelta(days=7):
            print(m[0], m[1], m[5])

    print("\n--- Active Members Per Plan ---")
    for plan in PLANS:
        count = sum(
            m[3] == plan and date.fromisoformat(m[5]) >= today
            for m in members
        )
        print(plan, ":", count)

    print("\n--- Monthly Revenue ---")
    revenue = {}
    for p in read("payments.txt"):
        month = p[1][:7]
        revenue[month] = revenue.get(month, 0) + int(p[2])

    for month, amount in sorted(revenue.items()):
        print(month, "Rs.", amount)

    month = input("\nEnter month (YYYY-MM): ")
    visits = {}

    for c in read("checkins.txt"):
        if c[1][:7] == month:
            visits[c[0]] = visits.get(c[0], 0) + 1

    print("\n--- Monthly Check-in Count ---")
    for m in members:
        print(m[0], m[1], ":", visits.get(m[0], 0))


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

    choice = input("Enter choice: ")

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
