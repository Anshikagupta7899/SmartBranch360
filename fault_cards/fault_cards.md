# SmartBranch 360 – Fault Cards

## Fault 1 – Incorrect VLAN Assignment

**Symptom:**  
A device cannot communicate with other devices in its intended VLAN.

**Possible Cause:**  
The switch access port is assigned to the wrong VLAN.

**Diagnostic Command:**
show vlan brief

**Resolution:**  
Assign the access port to the correct VLAN.

---

## Fault 2 – Trunk VLAN Not Allowed

**Symptom:**  
Devices in a VLAN cannot communicate across switches.

**Possible Cause:**  
The required VLAN is missing from the trunk allowed list.

**Diagnostic Command:**
show interfaces trunk

**Resolution:**  
Allow the required VLAN on the trunk.

---

## Fault 3 – Router Subinterface Misconfiguration

**Symptom:**  
A VLAN cannot reach its default gateway.

**Possible Cause:**  
Incorrect VLAN encapsulation or IP address on the router subinterface.

**Diagnostic Command:**
show ip interface brief

**Resolution:**  
Verify the dot1Q VLAN ID and gateway IP address.

---

## Fault 4 – DHCP Failure

**Symptom:**  
A client receives 0.0.0.0 or cannot obtain an IP address automatically.

**Possible Cause:**  
DHCP pool, VLAN, trunk, or client configuration problem.

**Diagnostic Commands:**
show ip dhcp pool
show ip dhcp binding

**Resolution:**  
Verify the DHCP pool, VLAN configuration, and connectivity to the DHCP server/router.

---

## Fault 5 – Guest Security Violation

**Symptom:**  
A Guest device can access resources belonging to the Server or Management VLAN.

**Possible Cause:**  
Missing or incorrectly configured access-control rules.

**Diagnostic Area:**  
ACL configuration.

**Resolution:**  
Apply and verify ACL rules that restrict Guest access to protected internal networks.