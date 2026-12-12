# Setting a deck's options in Anki desktop

Load when the user asks to configure an imported deck, by hand or by driving the screen (computer use). Measured on Anki desktop for macOS, English interface; menu names can differ on other versions. If your agent cannot drive the screen, give the user the steps below to do by hand.

## Golden rule: a dedicated preset, never "Default"

The `Default` preset is shared by every deck of the collection. Changing it changes the other decks too.

1. Open the options from the **parent** deck: click the deck name, then the **Options** button at the bottom of the overview page.
2. Arrow to the right of **Save**, then **Add Preset**, and name the preset after the deck.
3. Set the values (table below).
4. Arrow to the right of **Save**, then **Save to All Subdecks**. A plain **Save** leaves the sub-decks on their old preset.
5. Check in the deck list that each sub-deck shows the new limit in the New column.

## Where each setting lives (page order)

| Section | Field | Note |
|---|---|---|
| Daily Limits | New cards/day, Maximum reviews/day | **Preset** tab (not "This deck" or "Today only") |
| Display Order | New card gather order = `Deck` | sub-decks are gathered in alphabetical order: prefix modules `0 - `, `1 - `... |
| FSRS | FSRS switch, Desired retention | the switch carries a globe icon: it applies to the **whole collection**, not just the preset. Tell the user |
| Burying | Bury new / review / interday learning siblings | essential for a two-card note type (Listening, then Production the next day) |
| Easy Days | one slider per day | drag the slider to the central mark = `Reduced`. Section absent on older versions |

"Optimize Current Preset" is only useful after a few hundred reviews: do not run it on a new deck.

## Driving Anki by computer use: measured pitfalls

- **Background unusable**: background screenshots of Anki (Qt WebEngine) stay frozen on the old content, and the Options window does not appear. Switch to full-screen control at the first discrepancy.
- **Scrolling**: the mouse wheel does not scroll the options page. Click an empty area of the page, then use the `pagedown` / `pageup` keys.
- **Toggles**: some clicks are refused ("Could not verify which document this window is editing") with no cause found; a given switch can resist several attempts. Do not force it: finish the rest and ask the user to tick that box.
- **Sync**: the Sync button opens "Account Required" if no AnkiWeb account is linked. The agent never types the password: leave the window open for the user.
- **Old deck**: a replaced deck stays in the collection after the new one is imported. Deleting it is final: propose it, never do it without explicit agreement.
