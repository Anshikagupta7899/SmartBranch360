from pathlib import Path
import re
from datetime import datetime

BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "show_outputs.txt"
REPORT_FILE = BASE_DIR / "report.txt"


# --------------------------------------------------
# Utility
# --------------------------------------------------

def section(text, name):
    """
    Extract a section between:
    ===== NAME =====
    and the next ===== marker.
    """
    pattern = rf"=====\s*{re.escape(name)}\s*=====(.*?)(?=\n=====|\Z)"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)

    if match:
        return match.group(1).strip()

    return ""


# --------------------------------------------------
# Checks
# --------------------------------------------------

def check_vlans(text):
    results = []

    vlan_section = section(text, "SHOW VLAN")

    required_vlans = {
        "10": "EMPLOYEE",
        "20": "GUEST",
        "30": "SERVER",
        "99": "MANAGEMENT"
    }

    for vlan_id, vlan_name in required_vlans.items():

        pattern = rf"^\s*{vlan_id}\s+{vlan_name}\s+active"

        if re.search(pattern, vlan_section, re.MULTILINE | re.IGNORECASE):
            results.append(
                ("PASS", f"VLAN {vlan_id} ({vlan_name}) is configured.")
            )
        else:
            results.append(
                ("ERROR", f"VLAN {vlan_id} ({vlan_name}) is missing or inactive.")
            )

    return results


def check_trunk(text):
    results = []

    trunk_section = section(text, "SHOW TRUNK")

    if not trunk_section:
        return [("ERROR", "Trunk information was not found.")]

    if re.search(r"trunking", trunk_section, re.IGNORECASE):
        results.append(("PASS", "Trunk port is operating in trunking mode."))
    else:
        results.append(("ERROR", "No active trunking port detected."))

    required_vlans = ["10", "20", "30", "99"]

    for vlan in required_vlans:

        if vlan in trunk_section:
            results.append(
                ("PASS", f"VLAN {vlan} is allowed on the trunk.")
            )
        else:
            results.append(
                ("ERROR", f"VLAN {vlan} is NOT allowed on the trunk.")
            )

    return results


def check_router_interfaces(text):
    results = []

    interface_section = section(text, "SHOW IP INTERFACE BRIEF")

    required_interfaces = {
        "GigabitEthernet0/0.10": "10.10.10.1",
        "GigabitEthernet0/0.20": "10.10.20.1",
        "GigabitEthernet0/0.30": "10.10.30.1",
        "GigabitEthernet0/0.99": "10.10.99.1"
    }

    for interface, expected_ip in required_interfaces.items():

        pattern = rf"{re.escape(interface)}\s+{re.escape(expected_ip)}.*up\s+up"

        if re.search(pattern, interface_section, re.IGNORECASE):
            results.append(
                ("PASS", f"{interface} is up/up with IP {expected_ip}.")
            )
        else:
            results.append(
                ("ERROR", f"{interface} is missing, down, or has an incorrect IP.")
            )

    return results


def check_dhcp(text):
    results = []

    dhcp_section = section(text, "SHOW IP DHCP POOL")

    required_pools = [
        "EMPLOYEE",
        "GUEST",
        "MANAGEMENT"
    ]

    for pool in required_pools:

        if re.search(rf"Pool\s+{pool}", dhcp_section, re.IGNORECASE):
            results.append(
                ("PASS", f"DHCP pool {pool} is present.")
            )
        else:
            results.append(
                ("ERROR", f"DHCP pool {pool} is missing.")
            )

    return results


def check_ip_plan(text):
    results = []

    interface_section = section(text, "SHOW IP INTERFACE BRIEF")

    expected = {
        "10": "10.10.10.1",
        "20": "10.10.20.1",
        "30": "10.10.30.1",
        "99": "10.10.99.1"
    }

    for vlan, gateway in expected.items():

        if gateway in interface_section:
            results.append(
                ("PASS", f"VLAN {vlan} gateway {gateway} is present.")
            )
        else:
            results.append(
                ("ERROR", f"VLAN {vlan} gateway {gateway} is missing.")
            )

    return results


def check_security():
    return [
        (
            "WARNING",
            "Guest VLAN should be blocked from accessing the Server VLAN using an ACL."
        ),
        (
            "WARNING",
            "SSH access should be restricted to the Management VLAN."
        ),
        (
            "WARNING",
            "NAT/PAT should be configured for Internet access."
        )
    ]


# --------------------------------------------------
# Report Generation
# --------------------------------------------------

def generate_report(results):
    total = len(results)
    passed = sum(1 for status, _ in results if status == "PASS")
    errors = sum(1 for status, _ in results if status == "ERROR")
    warnings = sum(1 for status, _ in results if status == "WARNING")

    lines = []

    lines.append("=" * 65)
    lines.append("SMARTBRANCH 360 - PYTHON CONFIGURATION CHECKER")
    lines.append("=" * 65)

    lines.append(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    lines.append("")
    lines.append("SUMMARY")
    lines.append("-" * 65)

    lines.append(f"Total checks : {total}")
    lines.append(f"PASS         : {passed}")
    lines.append(f"ERROR        : {errors}")
    lines.append(f"WARNING      : {warnings}")

    lines.append("")
    lines.append("DETAILED RESULTS")
    lines.append("-" * 65)

    for status, message in results:

        if status == "PASS":
            symbol = "[PASS]"
        elif status == "ERROR":
            symbol = "[ERROR]"
        else:
            symbol = "[WARNING]"

        lines.append(f"{symbol} {message}")

    lines.append("")
    lines.append("=" * 65)
    lines.append("END OF REPORT")
    lines.append("=" * 65)

    REPORT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    return passed, errors, warnings


# --------------------------------------------------
# Main Program
# --------------------------------------------------

def main():

    if not INPUT_FILE.exists():

        print("ERROR: show_outputs.txt was not found.")
        print("Please place show_outputs.txt in the same folder as checker.py.")
        return

    text = INPUT_FILE.read_text(
        encoding="utf-8"
    )

    all_results = []

    print("\nSmartBranch 360 Configuration Checker")
    print("-------------------------------------")

    print("\nChecking VLANs...")
    all_results.extend(check_vlans(text))

    print("Checking trunk configuration...")
    all_results.extend(check_trunk(text))

    print("Checking router subinterfaces...")
    all_results.extend(check_router_interfaces(text))

    print("Checking DHCP configuration...")
    all_results.extend(check_dhcp(text))

    print("Checking IP addressing...")
    all_results.extend(check_ip_plan(text))

    print("Checking security requirements...")
    all_results.extend(check_security())

    passed, errors, warnings = generate_report(all_results)

    print("\n-------------------------------------")
    print("CHECK COMPLETE")
    print("-------------------------------------")

    print(f"PASS     : {passed}")
    print(f"ERROR    : {errors}")
    print(f"WARNING  : {warnings}")

    print(f"\nReport saved to:")
    print(REPORT_FILE)


if __name__ == "__main__":
    main()