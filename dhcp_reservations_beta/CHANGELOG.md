# Changelog

## 1.64.0

**Security: the UniFi login moves out of the app configuration.** App options can be read in plain text through the Supervisor API (by every Home Assistant administrator, every admin token – also MCP tools – and apps with the manager role) and are part of every backup.

- **The login is set in the app:** *Actions › UniFi access…* (opens by itself when no login is set). The login is tested first and stored only if UniFi accepts it – in the app's private storage (`/data/credentials.json`, mode 0600), **excluded from backups**. Afterwards the dialog only shows «Set ✓ / Replace»; the password is never shown again and never sent to the browser. Only Home Assistant administrators can change it.
- **Migration – nothing to do:** at the first start the app moves `username` and `password` from the configuration into its private storage and removes them from the configuration (the log says so, without the values). **Older backups still contain the password** – change it in UniFi if those backups are not encrypted or were shared. After restoring a backup, enter the login again.
- **The API key is gone:** UniFi API keys can only be created by an Owner or Super Admin and carry their full rights. The option `api_key` is removed from the configuration – and with it saving the firewall rule order: *Try another order* is now a preview only; move the rules in UniFi to keep an order.
- **New option `read_only`:** the app changes nothing in UniFi, so a UniFi account with the **View Only** role is enough. Write buttons are hidden, the app itself refuses every write request, a «Read only» tag shows the mode. A UniFi 403 on a change now says which role is missing.
- **Secrets never leave the app:** the password is replaced by `***` in every log line (also debug output), error message and API answer; it is not in exports or versions.
- **Documentation:** which UniFi role is needed and why (View Only for read-only, Site Admin for changes, never Owner/Super Admin), why there is no API key and why `!secret` is not used, and how the certificate pinning (trust on first use) works.

## 1.63.1

- **CleanUp waits for the gateway before reconnecting:** after changed reservations UniFi first provisions them to the gateway (often 30–60 s). Clients reconnected before that got their old address again – the check then said «0 of 20 already use their new IP». Now CleanUp waits until the gateway is ready, then reconnects.
- **Second pass with up to three rounds:** a WiFi client that still sits on its old address (some take their time) is reconnected once more and the blocked moves are tried again.
- **No failure listed twice** in the popup; the second pass works with the reservations as they are now (no stale entries).

## 1.63.0

- **CleanUp works with UniFi's check «FixedIpAlreadyUsedByClient»:** UniFi refuses a fixed IP while another device still uses that address. CleanUp now moves first the devices whose new address is free, then reconnects the WiFi clients so they leave their old addresses, and moves the rest in a second pass on fresh data (new step in the popup). A move whose address is still in use is reported by name («.18 is still used by X – CleanUp can move it once that device has left the address») instead of the raw controller error.
- **Gapless plans only what can be freed now:** the address of a wired device that is online is no longer handed to another device in the same run – a wired device keeps it until its DHCP renewal. Offline devices and WiFi clients (reconnected) still free theirs.

## 1.62.3

- **CleanUp «auto» finds a limit that fits:** the automatic limit no longer falls back to a fixed block that is too small when many devices sit on pool addresses for the moment (e.g. after an interrupted run). It takes the smallest block that holds the fixed IPs, and if the groups still do not fit it raises the limit in steps of ten – as far as the DHCP pool keeps its minimum. At that point the groups are packed without their reserve (the proposal says so); only if even that does not fit, it fails – naming the real reason (the pool needs at least N addresses for M dynamic clients).
- **Reconnecting leftovers alone can be applied:** WiFi clients that still use an old address count as something to apply («Apply 3 reconnects»), even when nothing has to move.

## 1.62.2

- **CleanUp picks up what an interrupted run left behind:** WiFi clients whose fixed IP is already set but that still use their old address are reconnected in step 5 too (listed there by name).
- **Reconnecting in the right order** (CleanUp and *Reconnect WiFi* of the multi-select): first the devices whose fixed IP is free right now, then – after 15 s – those whose fixed IP was still used by another device that has moved away in the meantime. This clears the red conflicts «reserved for A, used by B».
- **A proposal that does not fit is not applied in part:** with «The groups do not fit into the fixed range» nothing can be applied until the limit is raised (before, the moves that did fit could be applied).

## 1.62.1

- **CleanUp could hang while moving the fixed IPs:** when the target address of a device was still reserved for a device that does not move (e.g. because its own move failed), CleanUp moved that device back and forth between two spare addresses at the end of the network without end. Now such a move is reported – «.42 is still reserved for X» – and the other moves go on; every device is parked at most once for a real swap. If a run hung: reload the page, then open CleanUp again – it starts from the current state (or restore the version saved before the run).

## 1.62.0

- **CleanUp runs in the progress popup:** a list of all steps – save a version, change the DHCP pools, wait for the gateway, reconnect conflicting WiFi clients, move the fixed IPs, reconnect the moved WiFi clients, check the new addresses. Done steps show ✓ and their result, the running step the device and *n / total*, the next steps are numbered, steps that are not needed are greyed out. One progress bar for the whole run; the checks count down. At the end the data is refreshed; without problems the popup closes by itself, and the result with *Undo* stays below the proposal.

## 1.61.2

- **CleanUp «Gapless»** also uses the last address of an offline device without fixed IP once its DHCP lease has run out (lease time of the network): back online it has to ask DHCP again and gets another address – a reserved one is never handed to another device. Devices seen within the lease time still keep their address free; the hint says so.

## 1.61.1

- **CleanUp preview:** hovering a free address that the proposal does not hand out tells why – which device uses it right now, or was seen with it in the last 14 days and may come back (with the date), and whether it has a fixed IP. A click on such an address opens the settings of that device.

## 1.61.0

- **CleanUp «Gapless» (on by default):** the proposal also uses the addresses that the moving devices give up – it shows the result of a second run right away, without the gaps of addresses that are still in use by devices that move anyway. The reserve at the end of each group (up to the next multiple of ten) and the start at .10 stay. If a device's new address is still leased to the device that moves away, UniFi gives it a pool address for the moment (no duplicate IP) and its new address at the next renewal – CleanUp reports that after the check. Switch it off for the cautious layout of earlier versions.

## 1.60.1

- **Selection pane explains itself:** the summary says how many selected devices the filters hide (the selection keeps them), and below *Fix current IP* the reason for every device that is left out – already has a fixed IP, offline, address not in its override network (a fixed IP there would be refused by UniFi), address reserved for another client, or in no known network.

## 1.60.0

- **Progress of bulk changes:** one progress dialog for every bulk change – the multi-select actions (override network, remove override, fix current IP, release fixed IP, note, reconnect WiFi), CSV import, restoring a version, replace subnet and names from Home Assistant. It shows each step: the version saved first, then device *n / total* with its name and a progress bar, failures as a list. *Stop* ends after the current device. When done, the data is **refreshed automatically** (after reconnecting WiFi clients only once they had time to come back, with a countdown); without failures the dialog closes by itself. CleanUp keeps its own step-by-step view.

## 1.59.0

- **Multi-select: «Fix current IP».** The selected clients keep their current address as fixed IP – nothing changes on the devices, so you can tidy up and group them in the IP plan afterwards (CleanUp). Skipped: clients that are offline or already have a fixed IP, addresses outside a known network (or outside the override network), and addresses reserved for another client. A version is saved first, as with every bulk change.

## 1.58.0

- **Shelly Pro on Ethernet found in Home Assistant:** Home Assistant stores the base MAC of a Shelly, UniFi sees its Ethernet MAC (base + 3), so wired Shelly Pro devices had no HA device and no Shelly logo. When the MAC does not match, the app now also matches by the **IP** in the device's configuration URL in HA (only when exactly one HA device and one client have it), by the **hostname** `shelly…-<MAC>`, and – for wired Espressif devices – by **MAC − 1 … 3**. Matches by MAC are unchanged; a device found for two clients is used for neither. The detail panel shows how the device was matched (*Matched by*). The versions use the same rules.
- Unit tests for the matching (server and UI, same cases) run with every change.

## 1.57.0

Translations, accessibility and clean-up from the full review (package 3).

- **Translations:** the confidence of a recognised device type (*high / medium / low*), «ESP chip (Espressif)», the port summary in the zone matrix («all (2 devices)») and the title *New reservation* are translated.
- **Issues:** a reservation in a network that no longer exists shows one issue instead of two. New filter **Unused / outdated reservation** in *Issues* of the sidebar.
- **Accessibility:** the nodes of the graph are reachable for screen readers; table rows no longer carry an invalid selection attribute.
- **Clean-up:** views are saved with the shared, durable write; the path of a version is checked so code scanning (CodeQL) can see it stays in its folder; one hint text for the Integration API key; a duplicated path split removed.

## 1.56.0

Stability from the full review (package 2).

- **Saving:** files are written to disk completely before they replace the old ones (no empty version list after a power loss); a failed write leaves no temporary file. A lost or broken version list is rebuilt from the version files.
- **Memory:** the device history keeps only the newest 40 versions in memory; older ones are read again when needed.
- **Known devices:** the list behind the new-device notification forgets devices not seen for half a year – phones with private WiFi addresses no longer make it grow without end. (A device that returns after that counts as new again.)
- **Errors:** a request with a wrong value type is answered with a clear «Invalid request» instead of «Internal error». A read that fails with a controller server error logs in again at most once a minute (protects the console's login limit). Paging the Integration API always ends; a client that never sends its request no longer blocks a server slot.
- **Firewall rule wizard:** if the address of Home Assistant is unknown, a blocking rule towards the gateway or the console is refused – the app cannot rule out that it would lock itself out.
- **Teleport:** sessions without an id get a stable key from name and address.

## 1.55.0

Fixes from the full review and a safer connection to the console.

- **Firewall rules could not be created** (since 1.41.0): the wizard *Add firewall rule* always ended with «Internal error» – three checks (protocols, ports, domains) had been removed with old code. They are back. A new automatic check (GitHub Actions: pyflakes, UI scripts, language files) catches such undefined names before a release.
- **Certificate pinned automatically:** with `verify_ssl` off (the self-signed UniFi certificate) the app now remembers the console's certificate on the first connection and checks it on every connection after that. If it changes – after a firmware update, a reset or a new console, or because someone intercepts the connection – the app stops and shows the old and the new fingerprint; *Trust the new certificate* continues after a confirmation. A configured `certificate_fingerprint` still wins.
- **Connection «Unknown»:** a client locked to an access point stays *WiFi* (AP lock visible and editable, CSV import and restore work again); offline devices with an unknown connection have the *Wake on LAN* button again.
- **Login:** a failed site lookup no longer leaves a half-ready session; a request to the UniFi Integration API no longer blocks all other controller requests, and an expired session is renewed there too.
- **Versions:** old automatic versions are removed even while the controller is unreachable.
- **Multi-select:** with the column chooser open, *Add reservation* no longer shows the details and the selection pane on top of each other.
- **Since your last visit:** after the update to 1.53 and later, custom firewall rules are no longer reported as changed once.

## 1.54.0

- **New issue «Unused reservation»:** a fixed IP of a client that never connected or was not seen for more than 180 days – e.g. a reservation on an old private WiFi MAC of a phone. The address is blocked for nothing; release it or move it to the current MAC.
- **New issue «Network no longer exists»:** the reservation points to a network that was deleted or recreated in UniFi (an old network id). The network of the fixed IP is then taken from its subnet.

## 1.53.3

- **Connection type:** an offline client whose uplink UniFi no longer knows was shown as *Wired* or *WiFi* from an old record (e.g. an iPhone as *Wired*). It is now *Unknown* – like the «–» in UniFi – with its own filter.

## 1.53.2

- Device details: *Locked to AP* showed «Nein» in every language – now «No», translated.
- The device history no longer shows an error when the server sends no version list.

## 1.53.1

- **Top bar:** the «1 | n» switch sits at the same height as the view and icon selectors.

## 1.53.0

Fixes and improvements from the full review of the new features.

- **List:** the IP follows the name directly, then all pills (fixed IP, connection, switch / AP with port, network, issues) flow in one block. Connection and port are now translated in the list too.
- **Selection pane:** it is only rebuilt when the selection or the data changes – an open matrix result, the scroll position and the column chooser are kept while you search or the data refreshes. The matrix is much faster with many devices.
- **Views:** switching to IP plan or firewall hides the selection pane and leaves the list mode cleanly; coming back shows it again.
- **Connection test / matrix:** IPv6-only rules no longer decide the (IPv4) test; custom rules that include new connections now count instead of being skipped.
- **Escape** leaves multi-select only when you are not typing and no menu is open; closing the bulk dialog with Escape no longer leaves it hanging.
- **Since your last visit:** a new rule on top no longer marks all other rules as changed; Teleport sessions no longer show up as new / removed devices. A click on «removed» lists the devices.
- **Bulk actions:** the counts on the buttons match the devices that are changed; texts for a single device read naturally; repeated «Reconnect WiFi» no longer stacks reloads.
- **Selection marks:** the highlight in the list follows the device; graph nodes known only by IP are marked too.
- **Accessibility:** matrix cells and graph nodes work with the keyboard (Tab, Enter); visible focus rings; selection state for screen readers; readable names for «1 | n»; purple numbers with better contrast in the light theme.
- **Medium-wide windows:** the selection pane takes at most half the window.
- **Recently changed:** the filter names the version it compares with.
- **Server:** Teleport sessions get a stable key.
- Clean-up: shared dialog backdrop, merged CSS for phones, removed unused code, shared helpers for icons, verdicts and device clicks.

## 1.52.10

- **Selection slider:** a mouse-pointer icon left of «1 | n» makes clear what the slider is for.

## 1.52.9

- **Tree and Graph:** the slider «1 | n» is offered there too. In «n» mode a click on a device in the tree or a node in the graph selects it (marked in purple) and the selection pane shows the summary, firewall matrix and actions – just like in the table.

## 1.52.8

- **Selection pane (desktop):** the pane grows with the firewall matrix – up to twice its normal width (800 px) – before the matrix starts to scroll sideways. With one device or on phones nothing changes.

## 1.52.7

- **Selection matrix:** the result of a clicked cell shows the device icon in front of both names in its title (Home Assistant logo, UniFi icon as fallback; 🌐 for the internet).

## 1.52.6

- **Selection matrix:** next to each number the device icon – the Home Assistant logo, the UniFi icon as fallback. Columns show number and icon side by side and stack them (number on top) when the cells get narrow; rows show the number on the left and the icon on the right.

## 1.52.5

- **List:** the extra information of a card – DHCP / Fix, connection type, access point or switch port, network – are pills right of the name (they wrap when needed); below only the IP (and the fixed IP when it differs) and the issues. The cards are shorter.

## 1.52.4

- **Selection pane:** the numbered devices moved into the summary (*Devices*, below *Reaches the internet*); each has a ✕ to remove it from the selection. The numbers are purple on dark grey – the same purple as the row and column numbers of the matrix, so they are easy to match.

## 1.52.3

- **Selection matrix:** the cells use the whole width of the pane – wide with few devices, narrower with more, down to the icon; only then the matrix scrolls sideways. The key (✓ ◐ ✕ ?) sits below the matrix; the arrows in the top left corner are gone.
- A click on a cell shows its result right above the matrix (below the numbered devices) instead of a dialog; the cell is marked, a second click or ✕ hides it.

## 1.52.2

- **Firewall matrix of the selection:** up to 30 devices (was 10). The devices are listed above as numbered pills; the matrix shows only the numbers, so it stays compact (scrolls sideways when needed). A small key explains ✓ ◐ ✕ ?.
- **Click a cell** for the details in a small dialog – the same result as the test in the device details: summary, deciding rules (links) and the services as chips (*All ports open* / *All ports blocked* when they agree).

## 1.52.1

- **Selection pane:** the summaries (connection, networks, virtual network override, internet access) are pills side by side in one card – much shorter. Order: summary, firewall matrix, actions at the bottom. The pane scrolls as a whole; the matrix keeps its full height on low windows.
- The multi-select switch is now a slider **1 | n**: *1* – click a device for its details; *n* – select several and change them together.

## 1.52.0

- **Multi-select uses the detail pane:** with the switch on, the pane on the right shows the selection instead of the bar at the bottom –
  - a summary: number selected, online, with fixed IP, and counts by connection type, network, virtual network override and internet access;
  - the actions (override network, remove override, release fixed IP, note, reconnect WiFi, firewall rule) as buttons;
  - **Firewall between the selected devices:** a small matrix like the zone matrix – each selected device as source (rows) and destination (columns) plus the internet; ✓ all allowed, ✕ all blocked, ◐ partly, ? not decided (ping and common services; hover a cell for the deciding rules). Up to 10 devices.
- Closing the pane ends the selection. On phones the pane takes the lower half of the screen (split screen) – select in the list above, summary and actions below. The bar at the bottom is gone.
- **Phones, top bar:** the count moves up next to the main menu as *X/Y* (e.g. 86/154); the multi-select switch takes its place on the right of the second row. The pencil for inline editing and the arrow of *Actions* are hidden on phones, so the menu row keeps to one line.

## 1.51.1

- **Target picker of the firewall test** opens as a dialog in the style of the IP picker: search at the top, *Internet*, then one box per zone with its devices (icon, name, IP) – side by side when there is room, below each other on narrow screens. Zones with devices come first. Every zone can be folded (open by default, remembered while the app is open); *All devices of the zone* selects the whole zone. Click selects, *OK* or a double-click takes it.

## 1.51.0

- **Firewall test moved into the device details** (*Network check & link*, below *Ping*): "Firewall: may this device reach [target] – Check". The target picker has a search at the top and lists *Internet*, then every zone with its devices below (icon, name, IP); a zone stands for all its devices.
- No protocol and port to choose any more: the check covers ping and common services (web, HTTPS, DNS, NTP, SSH, SMB, RTSP, MQTT, Home Assistant) and shows the result like the port check – one chip *All ports open* / *All ports blocked* when everything is the same, otherwise one chip per service (hover for the deciding rule). Without a rule the zone default counts.
- The test card on the firewall page and the extra button in the firewall section are removed.

## 1.50.2

- **Multi-select switch** in the top bar of the table and the list (next to the device count): on – click devices to select them; off – back to normal (the selection is cleared). *Escape* and *Done* also end it; *Actions › Select devices…* still works.
- The bulk bar shows the selection on the left and the actions on the right.

## 1.50.1

- **List:** the icon switch (None / UniFi / Home Assistant) is offered for the list too – the same choice as for the tree and the graph (in the Actions menu when the top bar has no room).
- New built-in view **Recently changed**, right below *Online*: devices that are new or were changed in the last 7 days (compared with the newest version that is at least a week old, plus devices first seen in the last 7 days). The sidebar filter *Baseline* has the matching option *Changed in the last 7 days*.

## 1.50.0

- **Test a connection** (Firewall page, below the matrix): choose *From* (a device or a zone), *To* (Internet, a zone or a device), protocol and port, and the app shows whether a new connection is **allowed or blocked**, which rule decides, and every rule on the way in UniFi's order with the reason it does not apply (other port, other devices, paused, special case …). Rules with a schedule are named as "only at certain times".
- Device details › Firewall: **Can this device reach …?** opens the test with the device as source.
- The test follows the same rules as the internet access chain: UniFi's built-in special rules do not decide normal traffic, and a rule that names the device under an older MAC counts for it.

## 1.49.0

- **Bulk changes:** *Actions › Select devices…* – click devices in the table or the list to select them (or *Select all shown*), then change them together in the bar at the bottom: **override network**, **remove override**, **release fixed IP**, **note**, **reconnect WiFi** and **firewall rule** (opens the wizard with the selected devices as source). Each change asks first and saves a version before it starts; the result says how many worked and why one failed. *Done* ends the selection.

## 1.48.0

- **What changed since your last visit:** above the table and the list a box shows, when something changed since you last marked it as seen – new devices, devices with new issues, changed fixed IPs, removed devices and changed firewall rules. Click a chip to show only those devices (click again to show all), *firewall rules* opens the firewall; *Mark as seen* hides the box until the next change. The comparison is stored in this browser.

## 1.47.0

- **Clients: Table · List · Tree · Graph.** The former list is now called *Table*; the new **List** shows one card per device – online dot, icon, name, IP type, IP (and the fixed IP when it differs), network, connection (switch port or access point) and the issues as pills. A tap opens the details. Same filters, search, sort and views as the table.
- Phones start with the List, wider screens with the Table; the app remembers your choice.

## 1.46.2

- Device details: the *Switch* section (the ports of the switch) is collapsed by default like *Firewall*; the open state is remembered.
- *Lookup vendor* and *random MAC* below the MAC address are translated.

## 1.46.1

- **IP plan** opens with *All networks* selected.
- **Top bar:** no button ends up outside the window any more (e.g. *Add reservation* in the IP plan with English labels). When the bar does not fit, the app shortens it step by step – button labels, menu labels, time, tab labels, count – and as a last resort wraps it into a second row. This works for every language and window width.

## 1.46.0

UX improvements from the review:
- **Firewall matrix:** a zone pair without a UniFi default now shows what your own rules do – *Rule: block*, *Rule: allow* or *Rules: mixed* (dashed frame) – instead of only "– (1)". A legend below the matrix explains the cells. On phones the source zones stay visible while the matrix scrolls sideways.
- **Versions on phones:** one card per version with all actions; the retention days stay inside the sentence.
- **View menu on phones** uses the full width and wraps long entries.
- **German:** one word per thing – *WLAN* (not WiFi / Wi-Fi), *Regel* (not Richtlinie, except UniFi's own menu name), *Aufräum-Vorschlag*; *Nicht mehr anheften* instead of *Lösen*.
- The main menu (Clients / IP Plan / Firewall) has tooltips when it shows icons only.
- The graph hint on touch screens no longer mentions Ctrl + wheel; search fields have a visible frame in the light theme.

## 1.45.2

Clean-up from the review (no visible change intended):
- The topology graph draws plain lines (cable solid, WiFi / mesh dashed); the leftovers of the former traffic graph are removed (arrow markers, port colours, data volume, selection state).
- One helper for the device icons in the IP plan, tree and graph – the Home Assistant host now shows the HA logo in the IP plan too (as in the topology); one helper for the rule symbols (✓ ✕ Ⅱ ↩).
- Dead and duplicated CSS removed, overlapping top-bar rules merged.
- Server: the unused endpoint `api/check_new` is removed; shared helpers for port profiles, the controller host and Home Assistant API calls.
- 90 translation keys that are no longer used removed from all languages.

## 1.45.1

Fixes from a full review:
- **Controller errors:** after a server error (HTTP 5xx) only *reads* are sent again. Changes (create a rule, restart a device, save a client …) are no longer repeated – the controller may already have applied them; the message says to refresh and check. If the console is restarting, the message says so instead of pointing at the password.
- A slow controller request (e.g. *Forget*, up to 90 s) no longer blocks all other requests – only the login is serialised.
- **Port VLAN:** the switch port of the Home Assistant host can no longer be changed (HA would lose its network and this app).
- **Versions on phones:** *Versions…* is in the Actions menu when the header has no room for its button.
- Fixed IPs can only be reserved in networks with a subnet; requests with an invalid body are refused cleanly; settings and rules are saved one at a time; the history cache is safe with parallel requests; paging of the UniFi Integration API no longer stops after 200 rules.
- AppArmor: the app can no longer write to its own program folder.
- About 35 missing translations (all languages), e.g. tooltips of the firewall matrix and rule chain, *(untagged)*, *Area*, *Separator*, *up to*, *default*, notes in the edit panel.
- A failed CSV download of a version shows an error; the tree no longer jumps back to the first filter hit on every refresh.

## 1.45.0

- Tree and Graph keep the view selector and show "X of Y devices" next to it – on phones too (narrow phones show the short form, e.g. 2/21).
- The icon switch of Tree and Graph moves into the *Actions* menu when the top bar has no room for it (always on phones).
- New built-in view *Online*, right below *All*: the same columns as *All*, filtered to online devices.
- Tree and Graph shorten the button labels like the list instead of overflowing.

## 1.44.3

- Top bar: the view selector (List) and the icon switch (Tree, Graph) sit lower, next to the tabs just above the line. On phones they are right-aligned and the gap between the menu and the tabs is smaller – the header is about 20 px lower.

## 1.44.2

- Phone: the icon switch is back for Tree and Graph – it takes the place of the view selector of the list and fits next to the tabs even on 320 px wide screens.

## 1.44.1

- Phone: the icon switch of Tree and Graph is hidden – there is no room for it. The last choice (default *HA*) still applies.

## 1.44.0

- Clients and Topology are merged: the menu item *Clients* now has three tabs – *List* (the client table), *Tree* and *Graph*. All three use the same filter pane; the icon switch appears only for Tree and Graph.
- Menu: Clients · IP Plan · Firewall.
- Phone: the tabs show icons only. Narrower windows shorten the top bar step by step (button labels, then menu labels, then tab labels) instead of overflowing.

## 1.43.2

- Topology graph: more compact layout – weaker repulsion, shorter links and a little more pull to the centre, so the nodes sit closer together.
- Topology graph: the legend shows *Filter hit* in purple, like the nodes.

## 1.43.1

- Topology graph: devices that match the filter are marked purple instead of red.

## 1.43.0

- Menu order: Clients, Topology, IP Plan, Firewall – Topology uses the same filter pane as Clients, so it now sits right next to it.

## 1.42.9

- Topology graph: the nodes are filled in the colour of the lines; the type colour (UniFi, Home Assistant, client …) is now the ring around the node.
- Topology graph: new button in the zoom controls to show or hide the labels (shown by default, the choice is remembered). Without labels the layout is more compact.

## 1.42.8

- When the controller answers with a server error (HTTP 5xx), the app logs in again and retries once. Before, a stale session (e.g. right after an update) showed *Controller error: HTTP 500* until the app was restarted manually.

## 1.42.7

- Topology: with the icon switch on *HA*, devices without a Home Assistant logo show their UniFi icon instead of an empty spot – in the tree and in the graph. *HA* is now the default icon setting.

## 1.42.6

- Device detail: the *Firewall* section is collapsed by default (the open state is remembered), and the expand/collapse arrow of the internet access chain is larger.

## 1.42.5

- Internet access chain: all rules sit on one level again – the green line bypasses paused rules and UniFi's built-in special rules with an arc above the icon.

## 1.42.4

- Internet access chain: UniFi's built-in special rules (Block Invalid Traffic, Block Non-Permitted Networks Out ULTE, …) no longer decide the chain – they stay at their place, dimmed and hanging below the line, and the green line passes over them. The chain judges normal traffic only.

## 1.42.3 – 2026-11-22

- **Internet access chain, opened:** one list in the order UniFi checks the rules, zone rules and the rules for this client mixed – numbered boxes in the look of the rule chain that wrap instead of scrolling. Each box says where it comes from: *Zone*, *Network · …* or *Client · MAC / IP* (or *other MAC*). Paused rules are grey.
- Below it, *More rules that name this client*: the rules of other zone pairs (or with the client as destination) that name it. The list moved out of the firewall card; without an internet chain (e.g. no zone) it stands on its own.

## 1.42.2 – 2026-11-22

- **Internet access chain** (device details) is titled *Client → External* and folds away (closed by default, remembered). Closed it shows one line: the device on the left, the internet on the right, the rule icons in between (✓ allow, ✕ block, Ⅱ paused, ↩ replies only). A green line runs from the device through the rules and stops at the first rule that blocks all normal traffic of the device; behind the internet a green ✓ or a red ✕ says at a glance whether normal traffic gets out.
- Paused rules are shown again (Ⅱ, grey) – they decide nothing.

## 1.42.1 – 2026-11-22

- **Internet access chain** (device details) also finds rules that name the device under an older MAC address: when a rule names a client with the same name but another MAC – typically a private WiFi address that changed – the rule counts for the device, is marked ⚠ and a note says how to fix it in UniFi. Network (VLAN) rules and device rules stay together in one chain.
- The pills *Last 24 hours* (blocked attempts, scans) moved right above the internet access chain.

## 1.42.0 – 2026-11-22

- **Device details:** above *Firewall* a small **rule chain for the internet access** of the device – the rules from its zone to *External* that concern it (source *Any*, the device itself, its IP or network), in their order, paused rules left out. The first rule that decides all its internet traffic is outlined, the rules after it are greyed out (never reached for this device). A click opens the rule in the firewall view.

## 1.41.11 – 2026-11-22

- **Phones, Topology:** the icon switch is right-aligned in the row of the tabs.

## 1.41.10 – 2026-11-22

- **Phones, Clients:** the view selector (e.g. *All*) sits on the left below the menu points, the buttons on the right in the same row.

## 1.41.9 – 2026-11-22

- **Phones:** *Refresh* and *Actions* (and *+*) sit at the top right in the row of the menu points; the tabs follow below on the blue line. The header is one row lower.

## 1.41.8 – 2026-11-22

- **Topology:** the icon switch sits in the header right of the tabs *Tree* / *Graph* (the row below is gone). With less room the labels get shorter – *None* → *Off*, *Home Assistant* → *HA* – and the label *Icons* is hidden.

## 1.41.7 – 2026-11-22

- **Topology:** the heading “Network topology” and its explanation are removed.
- **Phones:** the tabs are the last row of the header, so the active tab sits right on the blue line; *Refresh* / *Actions* are in the row above on the right (IP plan, Firewall and Topology alike).

## 1.41.6 – 2026-11-22

- **Filter pane:** *Baseline* and *Home Assistant* moved to the bottom.

## 1.41.5 – 2026-11-22

- **Topology:** the boxes *Clients* and *Offline devices* are gone – the topology follows the filters of the sidebar only. Without a filter it shows everything (offline devices too, like the client table); *Status: Online* hides offline devices, *Type: UniFi devices* shows the infrastructure without clients. The devices on the way to the hits are always shown.

## 1.41.4 – 2026-11-22

- **Topology:** offline devices appear only with *Offline devices* ticked – also while a filter or search of the sidebar is active (before, an active filter showed its offline hits too). Filtering for *Status: Offline* still shows them.

## 1.41.3 – 2026-11-22

- **IP plan › CleanUp proposal** starts with the strategy **Grouped by HA integration** instead of *Pool only*.

## 1.41.2 – 2026-11-22

- **Phones:** Firewall and Topology get the same header as the IP plan – menu points in the first row, the tabs below on the left, *Refresh* / *Actions* in their own row on the right above the blue line.

## 1.41.1 – 2026-11-22

- **Phones:** the header has the menu points in the first row; below them the tabs sit on the left on the blue line and *Refresh* / *Actions* are on the right. Menus are never wider than the screen; long entries wrap.

## 1.41.0 – 2026-11-22

- **Topology:** new switch **Icons – None / UniFi / Home Assistant** for tree and graph: no icons (plain dots), UniFi's device icons, or the logo of the Home Assistant integration a device belongs to. With icons the clients in the graph are drawn a little bigger.
- The graph zooms to fit again whenever the view or the *Graph* tab is opened.
- **Cleaned up:** the code of the former traffic graph and list is removed (time range, traffic filters, relation list, suspicious card, the `api/relations` endpoint). The suspicious-traffic check, its Home Assistant notification, the pills in the device details and the client filter stay.

## 1.40.0 – 2026-11-22

**Network becomes Topology:**
- The menu item is called **Topology** with the tabs **Tree** and **Graph**. The traffic graph and the traffic list are removed; the suspicious-traffic findings stay in the device details and in the client filter *Firewall blocks (24 h)*.
- The **sidebar has the same filters and search as Clients**. When a filter is active, the topology shows the matching clients and devices plus every device on the way from them to the internet; the graph zooms to fit the new set.
- *Notify me in Home Assistant about suspicious traffic* moved to the **Actions** menu.

## 1.39.1 – 2026-11-22

- **Topology graph** laid out like Home Assistant's Zigbee map: no fixed levels and no border any more – the devices spread freely, each access point or switch forms a cloud with its clients (the more clients, the longer their lines), clients with an unknown connection hang on one shared node.
- **Auto zoom**: once the layout has settled the view zooms so everything is visible; the new button next to + / − does it again at any time. Zooming or moving by hand ends it.

## 1.39.0 – 2026-11-22

**Relations becomes Network** – with the topology as the new start:
- **Topology** (tree, like UniFi's topology): Internet → gateway → switches → access points, the port (or *Mesh* for wireless uplinks) on each connection, the clients of each device in a list that folds away (open up to 6). Clients without a known connection are listed separately. Clients and offline devices can be switched on and off; a search marks the hits. A click opens the device's details.
- **Topology graph**: the same connections as a live force graph like the traffic graph – levels from top to bottom, cable solid, WiFi / mesh dashed, drag, zoom, click for details.
- **Traffic** and **List** are the former relations graph and list, unchanged (time range, filters, suspicious traffic, firewall comparison). Their flows are only read when one of these tabs is opened.

## 1.38.2 – 2026-11-22

- **Clients:** new filter **Firewall blocks (24 h)** in the sidebar – *Many blocked attempts (50+)*, *Scans or other suspicious traffic*, *No findings* – and a sortable column **Blocked (24 h)** with the number of blocked connection attempts (also in the standard view *Problems*). Same data as the pills in the device details, loaded in the background.

## 1.38.1 – 2026-11-22

- **Device details** show the suspicious-traffic findings of the last 24 hours for the device as pills, like in *Relations* (e.g. “⛔ 1600 connection attempts blocked by the firewall”). The findings are read once and kept 5 minutes on the server, so opening devices stays quick.

## 1.38.0 – 2026-11-22

- **Access points and switches** get a card at the bottom of their settings, like in UniFi: **Locate** (the LED blinks; click again to stop), **Restart** and – for access points – **Disable** / **Enable**. Restart and Disable ask first; the card then says what was sent. Not offered for the gateway (a restart would cut Home Assistant off too); switches cannot be disabled here.

## 1.37.2 – 2026-11-22

- **Port VLAN warning** only when the override really does not work: a wired device that already is in the wanted network (some switches and gateways assign the VLAN by MAC) gets no “Port VLAN is …” issue and no note.

## 1.37.1 – 2026-11-22

- **Reconnect** asks first in a small dialog (“Reconnect …? – Cancel / Confirm”). While it runs the button shows a spinner, and the WiFi card then says when it was sent (or why it failed) – no longer only a short message at the edge of the screen.

## 1.37.0 – 2026-11-22

- **Change the port VLAN:** the *Switch port* card in the settings of a wired device can change the native (untagged) VLAN of its switch port. The target network is preselected when the device does not match its port. Before changing, it lists all devices on the port that move along; a version is saved first and the other settings of the port are kept. Not offered for uplink ports, ports with a UniFi device behind them (it would lose its controller) and ports with a port profile – the reason is shown.
- UniFi's built-in “All” port profile counts as the default, not as a profile.
- **Details pane** never gets wider than the pane (no horizontal scrolling); the Home Assistant badge in the switch view has its intended small size.

## 1.36.3 – 2026-11-22

- **Reconnect** button for WiFi clients at the bottom of the settings: disconnects the device from the WiFi for a moment, it connects again and asks for a new IP address. Greyed out while the device is offline.

## 1.36.2 – 2026-11-22

- **Settings of a wired device:** a new card **Switch port** above *Virtual network override* always shows the switch, the port and the port VLAN; the note “The switch port decides here” appears in it when the chosen network does not match.
- When the switch port of a wired device is not known, the details say why (no switch reported, switch not adopted in this site, no port number).

## 1.36.1 – 2026-11-22

- **Switch view** turned by 90° so it fits the details pane: one row per port pair (odd left, even right), the devices beside their port with the full name; switches with up to 8 ports in one column.

## 1.36.0 – 2026-11-22

**Switch port VLAN of wired devices:**
- The details of a wired device show its **switch and port** and the **port VLAN**: the native (untagged) network, which networks are tagged (all / none / custom / all except …) and whether it comes from a port override, a port profile or the UniFi default. Read from the switch's port overrides and the port profiles.
- For wired devices the port's native VLAN decides the network – a *virtual network override* usually has no effect. When the override or the fixed IP points to another network than the port's native VLAN, the device gets the issue **Port VLAN is …** and a note explains how to move it (change the native VLAN of the port in UniFi; other devices on the port move too).
- The same note appears live in the settings while choosing an override or a network, and after *Prepare move…* in the firewall analysis.
- Network rules (“belongs in …”) mark wired devices with *(switch port)*.
- New table column **Port VLAN** (filterable by network).
- **Switch view** in the details of a wired device: the ports of its switch like in UniFi (odd on top, even below; GbE / FE / disconnected / disabled, PoE, uplink), its own port highlighted, the devices on the other ports above and below with their icon and the Home Assistant logo when HA knows them – a click opens that device.

**App:**
- Marked as **experimental** in the Home Assistant add-on store.
- Own **AppArmor profile**: the app may read and run what is in its container, but write only to its data folder and the runtime folders; only the capabilities it needs (incl. `net_raw` for ping), no mounting, no kernel settings. This raises the Home Assistant security rating from 7 to 8.

## 1.35.3 – 2026-11-16

**Relations:**
- A click on a device in the graph opens its details on the right again (dragging had swallowed the click). A click on an arrow or a row of the list opens the device that starts the relation (or the other end). Addresses without a known device and the internet say so.
- The notice “No allowed traffic in this time range” says how to switch it on: in UniFi Network, *Settings › CyberSecure › Traffic Logging*, set *Flow Logging* to *All Traffic* – with the note that names can differ between versions, some consoles need internal storage and some gateways only log blocked traffic.

## 1.35.2 – 2026-11-16

**Relations:**
- The search for logging switches in the UniFi site settings and its *Switch on* button are removed. They were found by name only and could hit an unrelated setting (e.g. `global_switch › flowctrl_enabled`, Ethernet flow control of the switches).
- The notice about allowed traffic now says what really happened: when the flows read are all blocked and the limit was reached, a device that keeps knocking filled it – choose a shorter time range. Without the limit it says that UniFi recorded only blocked connections.
- When blocked flows fill the limit, the app tries to read the allowed flows on their own (with a filter the console may understand; it is used only when the answer really holds allowed flows only). A pill then shows allowed and blocked flows. The suspicious-traffic check still counts all blocked attempts read.

## 1.35.1 – 2026-11-16

- **Client details:** *Home Assistant* and *Network check & link* (with the button to open the device) now come before the *Firewall* section.

## 1.35.0 – 2026-11-16

**Relations:**
- *Show in the graph* on *Suspicious network traffic* shows the relations of all suspicious devices, whatever is ticked above (internet, Home Assistant …) – before, unticked filters could hide all but one. The view is reset.
- **Is allowed traffic recorded?** When the flows read contain only blocked connections, a notice says so: relations between devices that may talk to each other are then missing. The site settings of UniFi are searched for matching logging switches (shown with their name and state); one that is off can be switched on after a confirmation. UniFi does not document these settings, so the switches are found by name.
- More space between the key figures and the *Suspicious network traffic* box.

## 1.34.1 – 2026-11-16

- **Relations:** the notice “Blocked connections may be missing” and *Enable logging…* are removed. The flows show blocked connections also for rules without logging; the logging switch of a policy only writes its matches to the syslog. Most of the rules it listed were UniFi's built-in ones (Block All Traffic per zone pair and similar), which log nothing by default.
- **Firewall:** the policy list has a new column **Logging** (on / off, sortable) instead.
- The filter *Blocked by the firewall* stays.

## 1.34.0 – 2026-11-15

**Relations:**
- New filter **Blocked by the firewall**, off by default: relations UniFi blocked completely are hidden, so you see first what got through. A pill shows how many are hidden. The sidebar views *Blocked by UniFi* and *Suspicious* and *Show* on a device still show them.
- **Firewall logging:** UniFi lists blocked connections only for block rules with logging. The page reads which block / reject rules do not log (custom and built-in), says so, and offers *Enable logging…*: it lists the rules and switches logging on in UniFi after a confirmation (a version is saved first). Rules UniFi does not let change are reported.

**Firewall:**
- The **zone matrix** is an even grid: every field has the same size and the same gap, labels wrap instead of stretching a column. New switch **Autofit / Fixed width** above the matrix: *Autofit* (default) fits all zones into the window width as long as a column stays readable, *Fixed width* gives every column 150 px and scrolls.

## 1.33.1 – 2026-11-15

Fix: *Show* on a suspicious device could show far fewer devices in the graph than the alert counted (e.g. “contacted 58 devices”, graph with 2).
- Blocked flows often come without MAC or network; they were merged into one “internet” node. Whether an end is in the network is now decided by its IP (private, link-local, multicast or a known subnet), and a flow without MAC is assigned to the device with the same IP.
- The alert counts only devices in the network; public IPs (e.g. time servers) are no longer counted as devices and appear as *Internet* in the graph.
- Relations without data (only blocked attempts) get a dashed line instead of none.
- *Show* lists all relations of the device, whatever is ticked above (internet, Home Assistant …), with the number of counterparts and blocked relations; the counts in the sidebar stay those of the whole network.
- Relations of suspicious devices are kept when there are very many pairs.

## 1.33.0 – 2026-11-15

**Relations** reworked:
- **Graph** and **List** are now two tabs in the header (the choice is remembered).
- The **graph** looks like Home Assistant's Zigbee map: plain dots with the name on the right and the zone and IP below, thin lines, devices that talk to many others (Home Assistant, servers, the gateway) are bigger, the internet is a square. It is a live force layout: drag a device and its neighbours follow and swing back. Zoom with Ctrl + wheel or the + / − buttons, move the view by dragging the background; ⟲ resets the view and the layout. Hovering a device highlights its relations.
- The **list** shows the names with IP, zone and network, an arrow for one-way or two-way traffic, the total data volume with a bar, and a coloured edge for suspicious or unexpected rows.
- **Suspicious network traffic** is grouped per device, with the device name instead of a repeated IP and the findings as chips; *Show* limits graph and list to that device. Scans from the internet are folded into one line.

## 1.32.1 – 2026-11-14

Fixes from a code review:
- **Suspicious traffic:** Home Assistant, the UniFi console and trusted devices that talk to many devices are no longer reported as scans; a scan needs a source in an untrusted zone or a large share of blocked attempts.
- **Lock-out protection** for new firewall rules also works when the Supervisor does not report Home Assistant's address (the host is then found by its name, like in the UI).
- **Relations:** devices known only by their IP are checked against IP rules – no more false “against the firewall rules”.
- The analysis and the tidiness score follow inline edits at once; the tidiness score is computed once instead of on every keystroke.
- Zone and network roles are guessed in one place (the server), so alerts and the Analysis tab agree; VPN networks get no role from their name.
- The check whether the zone-based firewall is enabled is cached for 10 minutes instead of running on every refresh.

## 1.32.0 – 2026-11-14

**Firewall analysis and recommendations** (new tab *Analysis* next to *Matrix*, in the look of the IP plan's CleanUp Proposal):
- **Device types** from the Home Assistant integration, hostname, name, vendor and open ports (ESPHome, Shelly, Tasmota, WLED, Zigbee coordinators, Hue, Cast, Sonos, TVs, printers, cameras, NAS …), with confidence and reasons; each can be set by hand.
- **Zone roles** (Trusted, IoT, Cameras, Servers …) guessed from the zone names, editable under *Zone roles…*.
- **Checks per device:** wrong zone for its type, no internet although it needs it, internet although it does not, Home Assistant cannot reach it, phones cannot reach it, mDNS needed.
- **Consistency of similar devices:** devices of the same HA integration, vendor or type with a different zone, internet access, rules or HA access – e.g. one Shelly that is missing from the rule the other Shellys are in.
- **Zone and VLAN structure:** empty or unused zones and networks, zones that allow each other everything (merge?), zones and VLANs that mix computers with IoT devices (split?), devices that share the same exceptions (own zone?), guest networks outside the Hotspot zone, flat networks.
- **Recommendations** with *Create rule…* (opens the wizard pre-filled) and *Prepare move…* (sets the Virtual Network Override in the edit panel).
- **Segmentation score** and **Tidiness score** (rule hygiene, like the IP plan's tidiness) per zone in the sidebar.
- The sidebar filter *Firewall analysis* finds devices with findings in the client table.

**Firewall rules:**
- **Rule chain** of a zone pair: a swimlane from left to right (✓ allow, ✕ block, 🔒 built-in) that shows which rule decides first, rules that never apply, redundant rules and rules without effect.
- **Change the order** with the ⠿ handle or ↑ ↓ and save it in UniFi (needs the new option `api_key`); a version is saved first.
- **Add firewall rule** (header button on the Firewall page, and *Create firewall rule for this client…* in a client's settings): a guided wizard – allow or block, from, to, traffic, check. It shows what decides the traffic today, warns when the rule would change nothing or another rule wins, and refuses rules that would lock Home Assistant out of the UniFi console. A version is saved first.
- Matrix cells show the ports custom rules open or close; risky Allow All pairs are marked.
- *Changed since* a version marks new and changed rules; the version list shows the number of policies; *Compare* shows when a device changed its firewall zone.
- If the zone-based firewall is switched off in UniFi, the page says so (with the number of classic rules) and how to switch it on.

**Client panel:** coloured zone strips (*Reaches* / *Reachable from*), a table with what applies to the client zone by zone and which rule decides, open ports per zone, paused rules with what would change if they were active.

**Relations** (fourth view): a graph of who talks to whom from UniFi's traffic flows (1 h – 7 days or from – to), one arrow per direction with the width of the data volume and the colour of the port. Filters: within a zone, within a VLAN, across VLANs, to the internet, same vendor, same HA integration, with Home Assistant, unexpected, suspicious, against the firewall rules, blocked by UniFi; Internet, Home Assistant, UniFi devices, NAS / server and printers can be hidden.
- **Suspicious network traffic:** scans, many blocked attempts, remote-access ports from IoT or guest devices, connections from untrusted into trusted zones – optionally as a Home Assistant notification and the event `clients_reservations_suspicious_traffic` (checked every 10 minutes).

## 1.31.0 – 2026-11-13

**Firewall (read only)** – the zone-based firewall of UniFi Network 9+ next to the clients and the IP plan:
- New page **Firewall** (switch *Clients / IP Plan / Firewall*): the **zone matrix** like in UniFi (Allow All, Block All, Allow Return and the number of custom policies per zone pair). Click a cell, a row or a column header to filter the **policy list** below; filters for IPv4, IPv6, built-in, custom and paused policies, and a search. A click on a policy shows source and destination in full, with links to the devices.
- The sidebar lists the **zones** with their networks, devices and policies; *Show … devices* opens the clients of a zone.
- New column and sidebar filter **Firewall zone** in the client table (at the end of the built-in view *All*; drag it where you like).
- Detail panel: new section **Firewall** with the device's zone and every policy that names it – by MAC, by its IP, through an address group or its network. A click opens the policy in the firewall view.
- **IP changes check the firewall:** CleanUp, Replace subnet, CSV import, Restore, the edit panel and inline edit warn when a policy uses the old IP (e.g. *Allow NAS 2 NVR → 192.168.1.10*), when the new IP falls under a policy, and when a device moves into another zone.
- **Versions** also save the zones and the custom policies. *Compare* has a new filter *Firewall* with new, removed and changed policies and zones.
- **Hits** and **Last Hit** per policy, read from UniFi's own counters (they count also without logging); sortable, and shown per policy in the detail panel.
- Sources and destinations as UniFi defines them: devices, IPs (also bound to one MAC), address groups, networks, domains, regions and IPv6 interface IDs, each also inverted (*Not …*).
- *Export JSON* on the firewall page downloads zones, policies and groups as the app read them – handy to check the view against UniFi.
- Nothing is written to the firewall. Consoles without the zone-based firewall show a hint instead.

## 1.30.0 – 2026-11-01

- **New standard views** in *Clients* (view menu): **Problems** (problems, IP ≠ fixed IP, not in override VLAN, duplicates, wrong network), **New devices** (first seen in the last 7 days, newest first), **Offline with fixed IP** (reservations of devices that are gone, oldest first), **Home Assistant** (devices known to HA, errors first) and **WiFi** (SSID, AP, AP lock, VLAN).
- New filter **New** in the sidebar: first seen today / in the last 7 / 30 days.

## 1.29.1 – 2026-11-01

- **Auto-Scale Network:** with UniFi's "Auto-Scale Network" on, UniFi manages subnet and DHCP range itself. CleanUp now says so for the affected networks and switches Auto-Scale off when it sets the pool; *Undo everything* switches it on again.
- Networks with Auto-Scale show an *Auto-Scale* badge in the network list and in the CleanUp table.
- CleanUp for all networks: a network with a problem (e.g. pool would get too small) is left out automatically instead of blocking the others.
- Translations: the remaining English sentences in the CleanUp steps are translated.

## 1.29.0 – 2026-11-01

Safer CleanUp, after a review by a network specialist:
- **New strategy "Pool only"** (now the default): the DHCP pool starts behind the highest fixed IP – no device changes its address.
- **Addresses in use are respected:** new addresses are never taken from devices seen online, UniFi devices, devices with their IP set on the device (they never renew), clients seen in the last 14 days or the Home Assistant host – in every strategy. Devices with an IP set on the device that would end up in the new pool are listed with a warning.
- **Home Assistant host without a fixed IP** (IP set on the host) is protected too, with a hint to reserve it.
- **DHCP pool:** its end stays where it is, it keeps at least max(30, 2 × dynamic clients) addresses, it never covers the gateway. Networks with the DHCP server off or relayed are not offered. The server re-reads the network right before the change and checks afterwards that UniFi took it.
- **Stop on failure:** if a pool change fails, no fixed IP is changed.
- **Waits for the gateway** to apply a new pool before devices are reconnected.
- **Check afterwards:** the result shows which devices already use their new IP, which take it at their next renewal (with the network's lease time) and which got a pool address instead.
- **Undo everything:** after a CleanUp, one click sets the pools and fixed IPs back to how they were (same safe order, Wi-Fi clients reconnected).
- *Forget client* shows a 5 s progress bar, then refreshes; a version is saved before (name, note and reservation can be restored).

## 1.28.2 – 2026-11-01

Fixes from a code review:
- **CleanUp no longer shrinks the DHCP pool** to make room for the Home Assistant host. The fixed block grows up to the host only automatically and only if the pool keeps a useful size; otherwise the host stays inside the pool as a reservation. A value typed into *up to* is never changed.
- The Home Assistant host and the gateway are protected everywhere: inline edit asks for the same confirmation (gateway: not editable), *Replace subnet* and *CSV import* skip them with a note.
- *Escape* in the IP picker or the Home Assistant warning no longer closes the device panel (and loses unsaved edits).
- *Forget client*: UniFi can take long – the app now waits longer, checks whether the client is gone and reloads; the panel closes instead of showing a time-out error. After *Remove reservation only* the panel shows the fresh state.
- Device names, notes and network names are never translated (a device called "Light" stayed "Light").
- Reserving the address the Home Assistant host already uses no longer shows the warning; host detection is stricter (Supervisor data first, name only as fallback).
- *Refresh* is an icon button that always stays visible; on narrow screens *Versions* is hidden first.
- Translations are cached per app version (faster start); "Conflict" in the hover box is translated.

## 1.28.1 – 2026-11-01

- IP plan tabs (*Current* / *CleanUp proposal*): calmer look – a box with background and slightly rounded tabs.

## 1.28.0 – 2026-11-01

- **More languages:** Nederlands, Polski, Português (Brasil) and Svenska – in the app and on its configuration page in Home Assistant. *Auto* picks them from the browser language.
- **Network check & link** (device details): the port check comes first, ping below it. Open web ports (HTTP/HTTPS) are larger blue buttons with a link icon and open the device's web page in a new tab.

## 1.27.1 – 2026-11-01

- The sidebar footer (version, language, theme) stays on one line in every language: the language is picked with a flag button (menu with flag and name, 🌐 = Auto), the theme switch shows only its icon (the tooltip names the theme).

## 1.27.0 – 2026-11-01

- **Languages:** new language selector at the bottom of the sidebar next to the theme switch – *Auto* (browser language), English, Deutsch, Schwiizerdütsch (Mundart), Français, Italiano, Español. The translations live in `app/static/i18n/<lang>.json` (key = English text, `{0}`, `{1}` … = placeholders) – corrections and new languages are welcome as pull requests.
- The app's configuration page in Home Assistant is translated too (German, French, Italian, Spanish).
- Dates and times follow the chosen language.

## 1.26.0 – 2026-11-01

- **Gateway:** the fixed IP settings are locked in its edit panel – its address comes from the network settings in UniFi. A note says so; *Remove reservation only* is hidden.
- **Home Assistant host:** a note in its edit panel, *Forget client* is hidden (for the gateway too), and changing or removing its fixed IP needs a confirmation: tick *I am aware that …* and click *Change anyway*.
- The *Free: …* suggestion link below the IP field is gone – use *Select* to pick an address in the IP plan.

## 1.25.1 – 2026-11-01

- *Pick a free IP*: no focus ring around *No icons* when the popup opens.

## 1.25.0 – 2026-11-01

- **Pick a free IP visually:** new *Select* button next to the IP field in the device settings. It opens the IP plan of the chosen network – click a free address to select it and confirm with *OK* (double-click takes it right away, *Cancel* keeps the field as it was); the icon switch (None / UniFi / Home Assistant) and the cell size work as in the IP plan; the DHCP pool, fixed IPs, dynamic clients, the gateway and the Home Assistant host are shown as in the IP plan, and the hover box tells who uses each neighbour. The address in the field and the device itself are outlined.

## 1.24.1 – 2026-10-31

- CleanUp: *Fixed IPs up to* can go back to the automatic suggestion – clear the field or click *Auto*. The suggestion is shown greyed in the empty field (`auto · 99`). Before, clearing the field set the end to .2.

## 1.24.0 – 2026-10-31

- **CleanUp never moves the Home Assistant host.** All integrations point to its address, so renumbering it would break them. The app reads the host's addresses from the Supervisor (new `hassio_api` permission, info calls only) and also recognises clients named *homeassistant*, *hassio* or *home-assistant*. The fixed block always reaches up to its address, so it never ends up in the DHCP pool either.
- The gateway (from the network settings) has its own colour (violet) in all plan grids and legends and a note in the hover box; a gateway that UniFi only lists as a client is never moved either.
- The Home Assistant host is shown in Home Assistant blue in the IP plan, the CleanUp grids and the hover box, with its own legend entry.

## 1.23.6 – 2026-10-31
- Wording: Home Assistant calls add-ons **apps** since 2026.2 – texts, hints and documentation now say *app* (e.g. *Settings › Apps › IP Manager for UniFi › Configuration*, *app log*). Nothing else changes; existing installations update as usual.

## 1.23.5 – 2026-10-31
- **CleanUp runs in a safer order:** 1 · save a version, 2 · change the DHCP pools, 3 · reconnect the conflicting (pink) Wi-Fi clients so they move into the new pool and free their address, 4 · move the fixed IPs, 5 · reconnect the moved Wi-Fi clients. Changing the pools first means no new device gets a dynamic address in the fixed block while the moves run; moved devices find their new address free.
- One confirmation up front instead of a second one for the pool at the end: *Apply …* lists all steps in this order, *Confirm & apply* runs them. Changing an option goes back to editing.
- CleanUp strategy order: *Minimal · Grouped by HA integration · Grouped by vendor*.
- New measure *Reconnect conflicting Wi-Fi clients* (on by default); wired or offline conflicts are listed and clear at their next DHCP renewal.

## 1.23.4 – 2026-10-31
- **Hover box in the IP plan:** a larger card per address – network, device(s) with icon, MAC, vendor, online status, fixed and current IP, Home Assistant integration – and in the CleanUp Proposal the concrete changes: who moves away or arrives (from → to, reconnect), conflicts (pink) and whether the address joins or leaves the DHCP pool.
- **Conflicts are pink** everywhere in the CleanUp Proposal – cells, arrows, the *Conflicts* column and summary – so they stand out from the orange dynamic leases.
- Conflicts are now also shown with *Preview changes* off (in the resulting plan), not only in the preview.
- The summary pill *Dynamic in fixed range* is now called *Conflicts*.

## 1.23.3 – 2026-10-31
- *Preview changes*: **conflicts are orange** – addresses in the new fixed block that a dynamic client currently uses get a bold orange frame, and a move onto such an address is drawn as an orange arrow on top of the others.
- UniFi devices with an IP set on the device are no longer counted as dynamic conflicts.

## 1.23.2 – 2026-10-31
- **Play** moved up into the *Preview changes* switch (appears when the preview is on).
- CleanUp for all networks: new column **Conflicts** – dynamic clients that currently use an address inside the new fixed block (0 when none; hover for the devices). They get a pool address at their next DHCP renewal.
- Uniform rounded look: the *Current / CleanUp Proposal* tabs have round tops, all switches are rounded pills and the selected option is blue – e.g. the CleanUp strategy *Minimal / Grouped by vendor / Grouped by HA integration* and the naming options in *Names from Home Assistant*.

## 1.23.1 – 2026-10-31
- **IP plan cell size Small / Large** (switch next to the icon switch, remembered): *Small* is a compact view – lower cells and 32 addresses per row when there is room; *Large* has tall cells with big icons. The height no longer changes with the icons: the address sits on the left, the icon on the right using the full inner height.
- **Fixed IP, in use** is now a blue frame with a light transparent fill (like *Dynamic, in use*) instead of a solid block; *Fixed IP, not in use* has a dashed frame.

## 1.23.0 – 2026-10-31
- **CleanUp Proposal for all networks at once:** select *All networks* and open *CleanUp Proposal*. Same strategy for every network; the fixed block is suggested per network or set as a percentage of each network (*Fixed block … %*). A table lists every network with something to tidy – fixed block, pool change, moves and tidiness before → after – each with a checkbox; the grids (and *Preview changes* with arrows) follow below. Every device stays in its network.
- **Overall tidiness** (average over all networks, weighted by their fixed IPs) on the *All networks* card, in its title and before → after in the multi-network proposal.
- Applying moves runs in a safe order: an address that is still reserved by another moving device is freed first, swaps go through a temporary free address (no more “already reserved” errors when renumbering in blocks). All pool changes are confirmed together at the end.
- Clicking a device in the CleanUp grid opens its details next to the proposal; the arrows follow when the panel opens.
- Icons in the *Clients / IP Plan* switch (list / grid). The header adapts to narrow widths (shorter labels instead of cutting off buttons).
- Fix: in the single-network proposal the pool change was skipped after the moves since 1.22.0.

## 1.22.1 – 2026-10-31
- **All networks** as first entry under *Networks*: all networks one below the other to scroll through (click a network title to show only that one), with totals and an average tidiness. *CleanUp Proposal* is disabled there – it works per network. The legend stays visible at the top while scrolling.
- **Preview changes** is now a prominent switch with an eye icon in the CleanUp options (blue when on).
- The tabs **Current / CleanUp Proposal** sit on a shared track like real tabs – the selected one is blue like the active switches and ends exactly on the header line, which is blue in the IP plan.
- IP plan with icons: the address now sits small in the top-left corner of each cell and the icon (UniFi or Home Assistant logo) is shown larger in the middle.

## 1.22.0 – 2026-10-31
- **IP Plan is a full page:** a switch *Clients / IP Plan* at the left of the header replaces the IP plan button and popup. In *IP Plan* the sidebar shows the networks on top and **all filters and the search below** – devices outside the filters are greyed out in the plan (e.g. search *shelly* or *Issues › In DHCP pool*). Clicking an address opens the device (or a new reservation) in the detail panel while the plan stays open, and the plan refreshes after saving. The choice is remembered. The tabs *Current / CleanUp Proposal* sit in the header next to the switch, the icon switch on the right.
- The detail panel now pushes the list / plan aside on tablets and narrow windows too instead of covering it (only phones still show it as an overlay).
- **CleanUp Proposal is a tab of the IP plan** instead of a separate dialog: *Current* (default) and *CleanUp Proposal*. The cleanup options (strategy, fixed range, pool, tidiness before → after) appear in the header of that tab, the measures below the grid, and *Apply* in the footer. Switching networks keeps you in the tab.
- **Preview changes** (checkbox) replaces the *Proposal / Changes* tabs: off shows the resulting plan, on shows every move as an arrow and plays the animation.
- The move arrows are now drawn in front of the address cells.

## 1.21.0 – 2026-10-31
- **IP plan:** the networks are now a pane on the left – one card per network with subnet, DHCP pool, fixed / in pool / dynamic / free and utilization. The selected network's title is larger and sits next to the *CleanUp Proposal* button.
- New **Tidiness score** (0–100) per network: fixed IPs outside the DHCP pool (up to 50 points), close together (30 – gaps of up to 10 addresses, e.g. one block per vendor, are fine) and without conflicts or devices on another IP (20). Green from 80, orange from 50, red below; the tooltip explains the points.
- **CleanUp Proposal** shows the tidiness before → after the checked measures, e.g. *56 → 100*.

## 1.20.0 – 2026-10-31
- The UniFi device icon now sits in the **UniFi Status** column, left of the online dot – the same layout as the Home Assistant column (logo + status). The *Name* column shows only the name.
- The *Columns* button is gone: **Clear filters** and **Customize columns** are now at the bottom of the filter pane, next to the version.
- IP plan: **CleanUp Proposal** moved up, right next to the network title. The icon switch *No icons / UniFi / Home Assistant* is shown as a clear pill switch.
- IP plan with *Home Assistant* icons: devices without a Home Assistant integration show their UniFi icon instead of nothing.

## 1.19.3 – 2026-10-31
- The project moved to the GitHub organization **ha-unifi-friends**: https://github.com/ha-unifi-friends/ha-ip-manager-unifi. The old repository URL keeps working (GitHub redirects it), so existing installations need no change.

## 1.19.2 – 2026-10-31
- *Names from Home Assistant*: **Already in the name** – *Add anyway / Skip / Replace* (replaces the *Skip if already in the name* checkbox). *Replace* first removes the area or integration from the name and then adds it at the chosen place, e.g. *Kitchen Light* with area as suffix → *Light-Kitchen*, *shellyLEDmatrix* with integration as prefix → *Shelly-LEDmatrix*. A name is never stripped completely.
- *Names from Home Assistant*: the column is now called **New name** (it includes area / integration when chosen). Fix: the help text no longer breaks into separate lines around *UniFi-managed*.

## 1.19.1 – 2026-10-31
- **Names from Home Assistant** never renames UniFi devices (access points, switches, gateway) or UniFi Protect cameras: UniFi is the golden record for their names, a new name would be synced back into Home Assistant. They are listed as *UniFi-managed* and cannot be selected.

## 1.19.0 – 2026-10-31
- **Names from Home Assistant** can add the **area** and/or the **integration** to the name – each *Off / Prefix / Suffix* – with a separator of your choice (`a b`, `a-b`, `a_b`, `a - b` or none), e.g. *Office Desk Lamp* or *Desk Lamp - ESPHome*. The proposed names, the *Rename / Same name* counts and an example update live; *Skip if already in the name* (on by default) does not add a part the name already contains – e.g. *shellyLEDmatrix* gets no *Shelly*. *CamelCase* starts every word upper case and continues lower case (e.g. *OfficeDeskLamp* with no separator). The setting is remembered per browser.
- Integrations are shown with their readable name (ESPHome, Shelly, UniFi Protect …).

## 1.18.3 – 2026-10-31
- *Not in override VLAN* now also lists offline devices whose last known network differs from their virtual network override (info *Last seen outside <network> (override)*; online devices keep the warning).

## 1.18.2 – 2026-10-31
- The **Fixed IP** is shown in yellow when the device's current (or last known) IP address is a different one – e.g. it has not renewed its lease yet. The tooltip shows the address in use.
- New filter **Issues › IP is not Fixed IP** for exactly these devices.
- **Virtual network override** in the device *Settings* (as in the UniFi app): put a client into a network regardless of its Wi-Fi or switch port. A fixed IP follows the chosen network; the *Overview* shows the active override.
- New column **Virtual network override** (between *Network* and *WiFi*, sortable and filterable); shown in yellow when the device is not in that network.
- New issue **Not in <network> (override)** and filter **Issues › Not in override VLAN**: the device is online but not in the network its virtual network override points to.

## 1.18.1 – 2026-10-31
- Fix: clicking a device further down the list made the table jump back to the top (Safari / Home Assistant app). Selecting a device now only moves the highlight; the scroll position stays.
- New default column order (built-in view *All* and *Columns › Restore*): UniFi Status, Home Assistant Status, IP, Name, IP address, Fixed IP, MAC address, Vendor, Connection type, Connection, Locked to AP, Network, WiFi, Issues, Reservation VLAN, First seen, Last seen, Note. *All* is sorted by IP address; devices without an IP come last.

## 1.18.0 – 2026-10-31
- Columns **UniFi Status** (formerly the unnamed status dot) and **Home Assistant Status**: the header shows only an icon so the columns stay narrow (full name as tooltip and in *Columns*). Both can now be sorted and filtered (UniFi: online / offline; HA: OK, partly unavailable, unavailable, integration error, disabled, known / not in HA).
- The built-in view *All* shows *Home Assistant Status* as second column.
- **Versions** record the Home Assistant status and integrations of every device (info only). *Compare* and the device *History* show changes as *HA status* (e.g. “OK (shelly) → Unavailable (shelly)”); the version CSV contains it too.
- Fix: with the filter pane hidden on a desktop, the table was squeezed into the narrow sidebar column.
- New column **IP** with a pill *Fix* (DHCP reservation, or a static IP set on a UniFi device) or *DHCP*; sortable and filterable. It is the third column of the built-in view *All* (use *Discard changes* on *All* if you changed that view before).
- **Light / dark switch** at the bottom of the filter pane: *Auto* (follows the system / browser) → *Light* → *Dark*, remembered per browser.
- The **add-on version** is shown at the bottom left of the filter pane.
- The toolbar always stays on one line: when the detail panel is open (or the window is narrow), the buttons collapse to icons instead of wrapping into a second row.
- **Open in HA** opens the Home Assistant device page in a new tab.
- **IP plan icons:** the *Show icons* checkbox is now a switch *No icons / UniFi / Home Assistant* on all IP plan views; *Home Assistant* shows the logo of the device's integration.
- **CleanUp Proposal:** new strategy *Grouped by HA integration* – fixed IPs in blocks per Home Assistant integration (e.g. all Shelly, then all ESPHome), devices not in HA last.
- **Home Assistant status:** buttons, events and updates no longer count – e.g. the UniFi integration's PoE *power cycle* buttons are unavailable on every port without PoE, so all switches and gateways showed *partly unavailable*. For a partly unavailable device, the detail panel lists the unavailable entities.

## 1.16.0 – 2026-10-31
- **Home Assistant link per device** (matched by MAC): new section *Home Assistant* in the detail panel with the integration logo, the HA device name, area and status (OK / partly unavailable / unavailable / integration error / disabled) and **Open in HA ›**, which opens the device page in Home Assistant.
- New column **Home Assistant** (integration logos + status dot) and sidebar filter *Home Assistant* (known / not known / unavailable, per integration). For clients, the UniFi integration's device trackers are ignored; for UniFi devices (access points, switches, gateway) the UniFi integration device is linked.
- Integration logos come from brands.home-assistant.io (allowed in the Content-Security-Policy).

## 1.15.1 – 2026-10-31
- Replace subnet, CSV import and restore: *Reconnect Wi-Fi clients afterwards* is now on by default.
- Conflicts in the previews (address already reserved, address in use, duplicate) link to the other device: *Open <device> ›* shows its details, and closing the panel returns to the dialog with everything still filled in.
- Dialog footers keep the buttons on one line on wide screens.

## 1.15.0 – 2026-10-31
- Renamed to **IP Manager for UniFi** (sidebar panel: *IP Manager*). Nothing else changes: the add-on slug, the stored versions, views and settings, and the event `clients_reservations_new_device` stay the same.

## 1.14.0 – 2026-10-31
Security hardening after a code review (SAST-style).
- **Certificate pinning** for the UniFi controller: new option `certificate_fingerprint` (SHA-256). At start the add-on logs the controller's fingerprint so it can be copied; with a pin, the connection (and the UniFi login) is only accepted if the certificate matches.
- **CSV exports** (table, comparison, version): cells starting with `=`, `+`, `-`, `@`, tab or CR get a leading `'` so spreadsheets do not execute them as formulas (device hostnames are chosen by the devices themselves). The CSV import removes this prefix again.
- **Ping, port check and Wake on LAN** only accept addresses inside the UniFi networks; the port check no longer follows HTTP redirects when it reads the page title.
- POST requests must be `application/json` (CSRF protection in depth).
- New-device notifications escape Markdown in names, vendors and networks.
- Unexpected errors return a generic message (details in the add-on log); responses carry `X-Content-Type-Options`, `Referrer-Policy` and a Content-Security-Policy for the UI.
- At most 32 requests in parallel and at most 2 pings at a time; the device history caches the versions; the files for known devices and vendors are written under a lock.
- Fix: the issues filter could fail right after a refresh while unknown vendors were being filled in.
- **Better error messages**: the banner now shows a hint what to check (controller address, local account / 2FA, certificate, site) and where to change it.
- **Site**: besides the internal name (usually `default`) the site can now be given by its display name (e.g. “Dream Machine Pro”); with only one site on the controller it is used automatically. Previously a name with spaces caused “URL can't contain control characters”.

## 1.13.2 – 2026-10-31
- IP plan: all networks are always listed; the whole dialog scrolls instead of the network table.
- The blue icon top left now hides and shows the filter pane – on phones as a slide-in menu (hamburger), on desktop to gain room for the table (remembered per browser).
- CleanUp Proposal: *Cancel*, *✕*, Esc and *Close* return to the IP plan.

## 1.13.1 – 2026-10-31
- CleanUp Proposal: tabs **Current / Proposal / Changes** to switch quickly between today's layout and the proposal. *Changes* draws an arrow from every old to the new address, marks the future DHCP pool and plays the moves as an animation (*▶ Play moves*).
- The moves are now listed directly below measure 1 (instead of in a separate tab); *Reconnect* is on by default.
- **Show icons** switch in every IP plan view – the device icon in each cell (remembered per browser).
- Button with a broom icon.

## 1.13.0 – 2026-10-31
- **CleanUp Proposal** (IP plan › *CleanUp Proposal* for the selected network): suggests a tidy layout – fixed IPs in a block at the start (e.g. .2 – .99), the DHCP pool behind it (e.g. .100 – .254), sized from the current number of fixed and dynamic clients.
  - *Proposal* tab: the IP plan after the cleanup (moved addresses highlighted, freed addresses dashed) and the measures, each with a checkbox: move fixed IPs, reconnect affected Wi-Fi clients, change the DHCP pool.
  - Strategies: *Minimal* (only fixed IPs in the future pool, on the gateway or used twice move) or *Grouped by vendor* (renumber in blocks of ten per vendor). The end of the fixed range can be adjusted.
  - *Moves* tab: like Replace subnet – checkbox per device, sortable, hint for devices known to Home Assistant (IP-based integrations may need an update).
  - The DHCP pool is changed in UniFi as the last step and only after a second confirmation. A version is saved before anything changes.

## 1.12.1 – 2026-10-31
- **Ping** in the detail panel (section *Network check*, next to the port check): 4 ICMP echos from Home Assistant's network with replies and min / avg / max round-trip time.
- **Vendor lookup**: the detail panel links the MAC to maclookup.app (*Lookup vendor*, only the vendor prefix is sent); random / private MACs are marked as such instead.
- Empty vendors are filled in the background via macvendors.com (option `vendor_lookup`, default on): only the 3-byte prefix is sent, max. 1 request per second, results are cached in the add-on. Such vendors show “(lookup)” in the table.

## 1.12.0 – 2026-10-31
- **Open ports** in the detail panel: *Check ports* tests about 30 common TCP ports (FTP, SSH, Telnet, HTTP/HTTPS and typical web UI ports such as 5000/5001, 8080, 8123, 8443, MQTT, RTSP, SMB, RDP, VNC, printers …) on demand, from Home Assistant's network. Web ports become links (with the page title); the result is stored per device.
- New issues *Telnet open* / *FTP open* and the filter *Issues › Insecure ports*.
- The check runs in small, slowed-down batches and only one device at a time, so UniFi IDS/IPS does not see a port scan burst.

## 1.11.0 – 2026-10-31
- **IP plan** (header): utilization per network (subnet, DHCP pool, fixed IPs in/outside the pool, dynamic leases, free addresses outside the pool, utilization bar) and an address grid per network – fixed IP in use / not in use, dynamic, conflict, gateway, free in pool, free. Click a device to open it, or a free address to reserve it.
- **New-device notifications**: the add-on checks every 2 minutes for MACs it has never seen and creates a Home Assistant notification plus the event `clients_reservations_new_device` (for your own automations). Options `notify_new_devices` (default on), `notify_networks` (names or VLAN IDs, empty = all) and `notify_random_mac` (default off). On the first start all current devices are learned silently.
- **Duplicates**: new issues *Duplicate name* and *Duplicate DNS name*; filter *Issues › Duplicates (IP / name / DNS)*.
- **Export hosts file** (Actions): fixed IPs with their local DNS record and a host name derived from the device name – for `/etc/hosts`, Pi-hole or AdGuard.
- **Network rules** (Actions): e.g. *Vendor contains “Espressif” → IoT*. Devices that match a rule but sit in another network get the issue *Expected in …*; filter *Issues › Wrong network*.
- **Wake on LAN** button in the detail panel for offline wired devices (via Home Assistant's `wake_on_lan` service if set up, plus a magic packet to the subnet broadcast and the device IP).
- New sidebar filter **Inactive**: not seen for more than 30 / 90 / 365 days, or never seen – combine with *Reservation › With fixed IP* to find stale reservations.

## 1.10.0 – 2026-10-31
- **Reconnect** (UniFi *kick-sta*): online Wi-Fi clients whose IP changes can be disconnected briefly so they request the new IP right away.
  - Edit: *Reconnect device after saving* (on by default) when the new fixed IP differs from the device's current IP. Wired devices show that they take the new IP at their next DHCP renewal.
  - Replace subnet and CSV import / restore: *Reconnect N Wi-Fi clients afterwards* in the footer (off by default); the preview shows per row whether the device will be reconnected. Clients are reconnected one per second; the table refreshes after about 20 s.
- Preview tables (CSV import, restore, replace subnet, names from HA, compare) can be **sorted by clicking a column header**; click again to reverse.

## 1.9.8 – 2026-10-31
- Detail panel: the *Edit reservation* button is replaced by **Open `http://<IP>`** (plus *HTTPS*), which opens the device's web interface in a new tab. It uses the current IP when the device is online, otherwise the fixed IP. Editing stays on the *Settings* tab.

## 1.9.7 – 2026-10-31
- **History** in the detail panel: for each device a timeline of what changed and in which version (name, note, fixed IP + network, AP lock, local DNS; IP and network moves in grey), plus the changes made since the latest version.

## 1.9.6
- Bulk dialogs (CSV import, restore, replace subnet, names from HA) now say in the footer that a version of the current settings is saved first, so every bulk change can be undone via *Versions › Restore*.

## 1.9.5
- Baseline filter simplified: one entry *Changed since …* per version (new devices + changed name, note, fixed IP, AP lock or DNS), for the baseline (★) and the latest versions, max. 5. IP or network moves alone do not count.
- Fix: an active baseline filter no longer hides all rows while the versions are still loading.

## 1.9.4
- The *Baseline* filter is always shown: with an explicit baseline it offers *New since …* and *Known at baseline*; otherwise *New since …* for each of the 5 latest versions; without versions a short hint.

## 1.9.3
- *Daily automatic version* moved from the Versions dialog to the add-on configuration (`daily_version`, default on).

## 1.9.2
- Fix: *Compare* reported every fixed IP without a stored network as changed (e.g. "192.168.1.23 → 192.168.1.23 · Management"). The reservation network is now resolved the same way on both sides; this also fixes already saved versions.
- New option *Keep automatic versions (days)* (`auto_version_retention_days`, default 30) in the add-on configuration.

## 1.9.1
- Replace subnet: dropdowns with the known networks above *From subnet* (with number of fixed IPs) and *To subnet*; picking a target network also sets *Target network*. Placeholders now read “e.g. …”.

## 1.9.0
- **Versions**: save the table as a version (manual, optional *Daily automatic version*, and always automatically *Before …* every bulk action: CSV import, replace subnet, names from HA, restore). Automatic versions are kept 30 days, manual / pinned / baseline until deleted. Rename, pin, delete, download as CSV.
- **Compare** a version with the current table or two versions with each other: new devices (with first seen, vendor, network, random-MAC hint and “same hostname as a removed device – probably a new MAC”), removed, changed (name, note, fixed IP, AP lock, DNS), IP changed and moved network. Export the comparison as CSV; *Open* jumps to the device.
- **Restore** a version through the import preview (checkbox per row); choose names, fixed IPs, notes, AP lock, DNS and re-creating forgotten clients. Devices added after the version are left untouched.
- **Baseline**: mark a version as baseline → sidebar filter *New since …* / *Known at baseline*. New column *First seen*.
- Header: *Names from HA*, *Replace subnet*, *Import CSV* and *Export CSV* are grouped under an **Actions** menu; on narrow screens the buttons show icons only.

## 1.8.1
- Fix: read the Home Assistant API token also from the s6 environment store (Names from HA failed with "API not available").

## 1.8.0
- **Inline edit** (toggle in the header): edit Name and Fixed IP directly in the table. Enter / ↑ / ↓ move to the next row, Esc reverts, an empty Fixed IP removes the reservation. The network is taken from the IP.
- **Names from HA**: proposes names from the Home Assistant device registry (matched by MAC), with preview, checkbox per row and “near match” for devices whose Wi-Fi/Ethernet MAC differ in the last byte. The add-on now has access to the Home Assistant API for this.
- Built-in view *DHCP Reservations* now includes *Last seen*.
- *Last seen*: “Never” when the controller has no timestamp; older than 24 h shown as YYYY-MM-DD.

## 1.7.0
- Renamed to **Clients & Reservations**; the count reads "Devices" (UniFi devices are included).
- **Views** (SharePoint-style): built-in *All* and *DHCP Reservations* (MAC, Name, Fixed IP, IP; only clients with a fixed IP). Save changes, save as new view, rename, delete, discard changes, set default. A view stores visible columns, column order, column filters, sidebar filters and sort. Views are stored in the add-on, so they are shared across browsers and devices.
- Dates in YYYY-MM-DD format (table, detail panel with exact last-seen time, CSV export).
- **Replace subnet**: move all fixed IPs from one subnet to another while keeping the host part (e.g. 192.168.30.x → 192.168.31.x), with preview, checkbox per row and checks for missing target network, gateway address, existing reservations and duplicates.

## 1.6.0
- Columns can be reordered by dragging the column header directly (a short click still sorts).

## 1.5.1
- Gateway shows "Internet (WAN)" as connection instead of its WAN port.

## 1.5.0
- UniFi devices (access points, switches, gateway) now show their real status, IP, network and uplink port (read from `stat/device`); they were shown as offline before. New sidebar filter *Type: Clients / UniFi devices*.
- Device pictures from Ubiquiti's fingerprint catalogue (same as the UniFi UI), with the built-in icon as fallback.
- Column order can be changed in *Customize columns* by dragging the grip (or arrow keys on the grip); remembered per browser, *Restore* resets it.

## 1.4.0
- Header bar at the top (deliberate deviation from UniFi): client count, last update, Refresh, Columns, Import CSV, Export CSV, Add reservation.
- Customize columns: show/hide each column (All, Restore, Done), remembered per browser. Also reachable from the sidebar.

## 1.3.0
- Everything in English: UI, messages, configuration, documentation.
- CSV export uses English column names; the import accepts both English and the German names from 1.2.

## 1.2.0
- CSV import with preview (new / change / unchanged / error), checkbox per row incl. select all, template download.
- Export also contains the local DNS record; an exported file can be re-imported unchanged.

## 1.1.0
- Look & feel modelled on UniFi Network: filter sidebar with counts, detail panel (overview/settings), dark/light.
- Connection type column (WiFi / Wired / Teleport), switch port for wired devices, WiFi SSID.
- Locked to access point: show, filter, set/clear; issue when a device is not on its locked AP.
- VLAN override is shown.

## 1.0.0
- First version: sortable/filterable table, edit, new, remove reservation, forget client, CSV export.
