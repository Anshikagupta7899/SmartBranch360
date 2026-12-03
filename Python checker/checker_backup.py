import re
from datetime import datetime

# ============================================================
# SMARTBRANCH 360 - NETWORK ASSURANCE CHECKER
# Cisco Virtual Internship 2026
# ============================================================

# ------------------------------------------------------------
# 1. EXPECTED NETWORK PLAN
# ------------------------------------------------------------

EXPECTED_VLANS = {
    "10": "EMPLOYEE",
    "20": "GUEST",
    "30": "SERVER",
    "99": "MANAGEMENT"
}

EXPECTED_GATEWAYS = {
    "10": "10.10.10.1",
    "20": "10.10.20.1",
    "30": "10.10.30.1",
    "99": "10.10.99.1"
}

EXPECTED_SUBNETS = {
    "10": "10.10.10.0/24",
    "20": "10.10.20.0/24",
    "30": "10.10.30.0/24",
    "99": "10.10.99.0/24"
}

EXPECTED_TRUNK_VLANS = {"10", "20", "30", "99"}

EXPECTED_DHCP_POOLS = {
    "EMPLOYEE",
    "GUEST",
    "MANAGEMENT"
}


# ------------------------------------------------------------
# 2. SAMPLE CISCO OUTPUT
# ------------------------------------------------------------
# Later you can replace these strings with actual
# "show" command outputs from Packet Tracer.
# ------------------------------------------------------------

VLAN_OUTPUT = """
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active
10   EMPLOYEE                         active    Fa0/2, Fa0/3, Fa0/4, Fa0/5
20   GUEST                            active    Fa0/6, Fa0/7
30   SERVER                           active    Fa0/8
99   MANAGEMENT                       active    Fa0/9
"""

TRUNK_OUTPUT = """
Port        Mode         Encapsulation  Status        Native vlan
Fa0/24      on           802.1q         trunking      1

Port        Vlans allowed on trunk
Fa0/24      10,20,30,99
"""

ROUTER_OUTPUT = """
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 10.10.10.1 255.255.255.0

interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 10.10.20.1 255.255.255.0

interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 10.10.30.1 255.255.255.0

interface GigabitEthernet0/0.99
 encapsulation dot1Q 99
 ip address 10.10.99.1 255.255.255.0
"""

DHCP_OUTPUT = """
Pool EMPLOYEE :
 Network 10.10.10.0 /24
 Default router 10.10.10.1

Pool GUEST :
 Network 10.10.20.0 /24
 Default router 10.10.20.1

Pool MANAGEMENT :
 Network 10.10.99.0 /24
 Default router 10.10.99.1
"""


# ------------------------------------------------------------
# 3. REPORT STORAGE
# ------------------------------------------------------------

results = []

passed = 0
warnings = 0
errors = 0


def report(status, message):
    global passed, warnings, errors

    results.append((status, message))

    if status == "PASS":
        passed += 1
    elif status == "WARNING":
        warnings += 1
    elif status == "ERROR":
        errors += 1


# ------------------------------------------------------------
# 4. VLAN CHECK
# ------------------------------------------------------------

def check_vlans():

    print("\n[1] VLAN CHECK")

    for vlan_id, vlan_name in EXPECTED_VLANS.items():

        pattern = rf"\b{vlan_id}\s+{vlan_name}\b"

        if re.search(pattern, VLAN_OUTPUT, re.IGNORECASE):
            report(
                "PASS",
                f"VLAN {vlan_id} ({vlan_name}) is present."
            )
        else:
            report(
                "ERROR",
                f"VLAN {vlan_id} ({vlan_name}) is missing or incorrectly named."
            )


# ------------------------------------------------------------
# 5. TRUNK CHECK
# ------------------------------------------------------------

def check_trunk():

    print("\n[2] TRUNK CHECK")

    if "trunking" in TRUNK_OUTPUT.lower():
        report(
            "PASS",
            "Trunk interface is operating in trunk mode."
        )
    else:
        report(
            "ERROR",
            "Expected trunk interface was not detected."
        )

    for vlan in EXPECTED_TRUNK_VLANS:

        if re.search(rf"\b{vlan}\b", TRUNK_OUTPUT):
            report(
                "PASS",
                f"VLAN {vlan} is allowed on the trunk."
            )
        else:
            report(
                "ERROR",
                f"VLAN {vlan} is missing from the trunk allowed list."
            )


# ------------------------------------------------------------
# 6. ROUTER SUBINTERFACE CHECK
# ------------------------------------------------------------

def check_router_subinterfaces():

    print("\n[3] ROUTER SUBINTERFACE CHECK")

    for vlan, gateway in EXPECTED_GATEWAYS.items():

        subinterface = f"GigabitEthernet0/0.{vlan}"

        if subinterface not in ROUTER_OUTPUT:
            report(
                "ERROR",
                f"Router subinterface {subinterface} is missing."
            )
            continue

        report(
            "PASS",
            f"Router subinterface {subinterface} exists."
        )

        if f"encapsulation dot1Q {vlan}" in ROUTER_OUTPUT:
            report(
                "PASS",
                f"VLAN {vlan} has correct 802.1Q encapsulation."
            )
        else:
            report(
                "ERROR",
                f"VLAN {vlan} has incorrect/missing encapsulation."
            )

        if gateway in ROUTER_OUTPUT:
            report(
                "PASS",
                f"Gateway {gateway} is configured."
            )
        else:
            report(
                "ERROR",
                f"Gateway {gateway} is missing."
            )


# ------------------------------------------------------------
# 7. DHCP CHECK
# ------------------------------------------------------------

def check_dhcp():

    print("\n[4] DHCP CHECK")

    for pool in EXPECTED_DHCP_POOLS:

        if re.search(
            rf"Pool\s+{pool}\s*:",
            DHCP_OUTPUT,
            re.IGNORECASE
        ):
            report(
                "PASS",
                f"DHCP pool {pool} is present."
            )
        else:
            report(
                "ERROR",
                f"DHCP pool {pool} is missing."
            )


# ------------------------------------------------------------
# 8. IP ADDRESS PLAN CHECK
# ------------------------------------------------------------

def check_ip_plan():

    print("\n[5] IP ADDRESS PLAN CHECK")

    for vlan, network in EXPECTED_SUBNETS.items():

        expected_gateway = EXPECTED_GATEWAYS[vlan]

        if network.split("/")[0].rsplit(".", 1)[0] in expected_gateway:
            report(
                "PASS",
                f"VLAN {vlan} uses subnet {network} with gateway {expected_gateway}."
            )
        else:
            report(
                "WARNING",
                f"VLAN {vlan} subnet/gateway should be reviewed."
            )


# ------------------------------------------------------------
# 9. SECURITY REQUIREMENT CHECK
# ------------------------------------------------------------

def check_security():

    print("\n[6] SECURITY REQUIREMENT CHECK")

    security_requirements = [
        "Guest VLAN must be isolated from Server VLAN.",
        "Guest VLAN must not access Management VLAN.",
        "Management VLAN should be allowed to manage network devices.",
        "SSH access should be restricted to Management VLAN.",
        "NAT should provide internet access for internal VLANs."
    ]

    for requirement in security_requirements:

        # These are design requirements.
        # Actual verification will be added when ACL/SSH/NAT
        # show outputs are supplied.

        report(
            "WARNING",
            "Planned security check: " + requirement
        )


# ------------------------------------------------------------
# 10. GENERATE FINAL REPORT
# ------------------------------------------------------------

def generate_report():

    print("\n")
    print("=" * 60)
    print("SMARTBRANCH 360 - ASSURANCE REPORT")
    print("=" * 60)

    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    print("\nRESULTS")
    print("-" * 60)

    for status, message in results:

        if status == "PASS":
            symbol = "[PASS]"
        elif status == "WARNING":
            symbol = "[WARNING]"
        else:
            symbol = "[ERROR]"

        print(f"{symbol} {message}")

    print("\n")
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)

    print(f"PASS     : {passed}")
    print(f"WARNING  : {warnings}")
    print(f"ERROR    : {errors}")

    if errors == 0:
        print("\nOverall Status: NO CONFIGURATION ERRORS DETECTED")
    else:
        print("\nOverall Status: CONFIGURATION ISSUES DETECTED")

    print("=" * 60)


# ------------------------------------------------------------
# 11. MAIN PROGRAM
# ------------------------------------------------------------

def main():

    print("=" * 60)
    print("SMARTBRANCH 360 NETWORK ASSURANCE CHECKER")
    print("=" * 60)

    check_vlans()
    check_trunk()
    check_router_subinterfaces()
    check_dhcp()
    check_ip_plan()
    check_security()

    generate_report()


if __name__ == "__main__":
    main()