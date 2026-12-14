"""Writes ha_match_cases.json: test cases for the HA matching (server.ha_match and haMatchAll in the UI).
Data from a real installation (Shelly Pro on Ethernet); run it after changing the cases."""
import json
import os


def shelly(did, name, mac, ip, domains=("shelly",)):
    return {"id": did, "name": name, "macs": [mac], "url": f"http://{ip}" if ip else "", "domains": list(domains)}


def client(mac, ip, host="", oui="Espressif Inc.", conn="wired", fixed=True, **kw):
    return {"mac": mac, "ip": ip, "fixed_ip": ip if fixed else "", "use_fixedip": fixed, "hostname": host, "oui": oui, "conn": conn, **kw}


PRO = [  # name, HA MAC (base), IP, client MAC (Ethernet = base + 3), hostname
    ("Zähler Allgemein", "2c:bc:bb:a6:df:b4", "192.168.30.94", "2c:bc:bb:a6:df:b7", "shellypro3em-2cbcbba6dfb4"),
    ("Zähler Kranhalle", "2c:bc:bb:b2:d0:d8", "192.168.30.95", "2c:bc:bb:b2:d0:db", "shellypro3em-2cbcbbb2d0d8"),
    ("Zähler Schlosserei", "ac:15:18:7a:96:b8", "192.168.30.96", "ac:15:18:7a:96:bb", "shellypro3em-ac15187a96b8"),
    ("Zähler Wohnung", "ac:15:18:7c:26:d8", "192.168.30.97", "ac:15:18:7c:26:db", "shellypro3em-ac15187c26d8"),
    ("shellypro3em-load", "2c:bc:bb:a5:eb:e4", "192.168.30.25", "2c:bc:bb:a5:eb:e7", "shellypro3em-2cbcbba5ebe4"),
    ("shellypro3em-grid", "2c:bc:bb:a5:cd:84", "192.168.30.23", "2c:bc:bb:a5:cd:87", "shellypro3em-2cbcbba5cd84"),
    ("shellypro3-Heizluefter-Schlosserei", "88:13:bf:f6:82:78", "192.168.30.21", "88:13:bf:f6:82:7b", "shellypro3-8813bff68278"),
    ("shellypro2-UV-Wohnung", "2c:bc:bb:9e:6a:a8", "192.168.30.19", "2c:bc:bb:9e:6a:ab", "shellypro2-2cbcbb9e6aa8"),
    ("shellypro2-heizung-Schlosserei", "2c:bc:bb:a0:7e:40", "192.168.30.17", "2c:bc:bb:a0:7e:43", "shellypro2-2cbcbba07e40"),
]
WIFI = shelly("wifi", "SchalterBureau", "ac:eb:e6:f1:0c:6c", "192.168.30.116")
WIFI_C = client("ac:eb:e6:f1:0c:6c", "192.168.30.116", "shellyplus1-acebe6f10c6c", conn="wifi")

cases = []
# 1 the real installation: every wired Pro by IP, the WiFi Shelly by MAC as before
devs = [shelly(f"d{i}", n, m, ip) for i, (n, m, ip, _, _) in enumerate(PRO)] + [WIFI]
clients = [client(cm, ip, h) for (_, _, ip, cm, h) in PRO] + [WIFI_C]
cases.append({"name": "real data: wired Shelly Pro by IP, WiFi Shelly by MAC", "clients": clients, "devs": devs,
              "expect": {**{cm: ["ip", [f"d{i}"]] for i, (_, _, _, cm, _) in enumerate(PRO)}, WIFI_C["mac"]: ["mac", ["wifi"]]}})
# 2 no configuration URL: the hostname names the base MAC
devs = [shelly(f"d{i}", n, m, "") for i, (n, m, _, _, _) in enumerate(PRO)]
clients = [client(cm, ip, h) for (_, _, ip, cm, h) in PRO]
cases.append({"name": "no URL in HA: matched by hostname", "clients": clients, "devs": devs,
              "expect": {cm: ["hostname", [f"d{i}"]] for i, (_, _, _, cm, _) in enumerate(PRO)}})
# 3 neither URL nor Shelly hostname: wired Espressif by MAC - 3
clients = [client(cm, ip, "esp-device") for (_, _, ip, cm, _) in PRO]
cases.append({"name": "no URL, other hostname: Ethernet MAC (base + 3)", "clients": clients, "devs": devs,
              "expect": {cm: ["mac_offset", [f"d{i}"]] for i, (_, _, _, cm, _) in enumerate(PRO)}})
# 4 the same IP on two HA devices: no IP match (and nothing else fits)
devs = [shelly("a", "A", "2c:bc:bb:00:00:10", "192.168.30.50"), shelly("b", "B", "2c:bc:bb:00:00:20", "192.168.30.50")]
cases.append({"name": "IP on two HA devices: no match", "clients": [client("2c:bc:bb:00:00:99", "192.168.30.50", "plug")], "devs": devs,
              "expect": {"2c:bc:bb:00:00:99": None}})
# 5 the same IP on two clients (e.g. an old offline entry): no IP match
devs = [shelly("a", "A", "2c:bc:bb:00:00:10", "192.168.30.60")]
cases.append({"name": "IP on two clients: no match", "devs": devs,
              "clients": [client("aa:00:00:00:00:01", "192.168.30.60", "x", oui=""), client("aa:00:00:00:00:02", "192.168.30.60", "y", oui="", fixed=False)],
              "expect": {"aa:00:00:00:00:01": None, "aa:00:00:00:00:02": None}})
# 6 a device that matched by MAC is not given to a second client by IP
cases.append({"name": "device already matched by MAC is not reused", "devs": [WIFI],
              "clients": [WIFI_C, client("aa:00:00:00:00:03", "192.168.30.116", "old", oui="", fixed=False)],
              "expect": {WIFI_C["mac"]: ["mac", ["wifi"]], "aa:00:00:00:00:03": None}})
# 7 the UniFi integration's tracker has the client MAC – it does not count, the Shelly device is found by IP
n, m, ip, cm, h = PRO[0]
cases.append({"name": "UniFi tracker with the Ethernet MAC does not block the match", "clients": [client(cm, ip, h)],
              "devs": [shelly("tracker", "unifi tracker", cm, "", ("unifi",)), shelly("d0", n, m, ip)],
              "expect": {cm: ["ip", ["d0"]]}})
# 8 MAC written in other forms in HA
cases.append({"name": "MAC formats: upper case, dashes, no separators", "clients": [client(cm, "", h, fixed=False), client("2c:bc:bb:a6:00:03", "", "x")],
              "devs": [shelly("d0", n, "2C-BC-BB-A6-DF-B4", ""), shelly("d1", "other", "2cbcbba60000", "")],
              "expect": {cm: ["hostname", ["d0"]], "2c:bc:bb:a6:00:03": ["mac_offset", ["d1"]]}})
# 9 MAC offset only for wired Espressif clients
cases.append({"name": "MAC offset not for WiFi or other vendors", "devs": [shelly("d1", "other", "2c:bc:bb:a6:00:00", "")],
              "clients": [client("2c:bc:bb:a6:00:03", "", "x", conn="wifi"), client("2c:bc:bb:a6:00:02", "", "y", oui="Apple, Inc.")],
              "expect": {"2c:bc:bb:a6:00:03": None, "2c:bc:bb:a6:00:02": None}})
# 10 two HA devices within the offset: ambiguous, no match
cases.append({"name": "two devices within MAC - 1 … 3: no match", "clients": [client("2c:bc:bb:a6:00:03", "", "x")],
              "devs": [shelly("d1", "one", "2c:bc:bb:a6:00:00", ""), shelly("d2", "two", "2c:bc:bb:a6:00:01", "")],
              "expect": {"2c:bc:bb:a6:00:03": None}})
# 11 one device found for two clients: counts for neither
cases.append({"name": "device found for two clients: neither", "devs": [shelly("d1", "one", "2c:bc:bb:a6:00:00", "")],
              "clients": [client("2c:bc:bb:a6:00:03", "", "x"), client("2c:bc:bb:a6:00:02", "", "y")],
              "expect": {"2c:bc:bb:a6:00:03": None, "2c:bc:bb:a6:00:02": None}})
# 12 a host name in the configuration URL is not an IP
cases.append({"name": "URL with a host name: no IP match", "clients": [client("aa:00:00:00:00:04", "192.168.30.70", "x", oui="")],
              "devs": [{"id": "n", "name": "N", "macs": ["11:22:33:44:55:66"], "url": "http://nas.local", "domains": ["synology_dsm"]}],
              "expect": {"aa:00:00:00:00:04": None}})

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ha_match_cases.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(cases, f, ensure_ascii=False, indent=1)
print(len(cases), "cases written to", path)
