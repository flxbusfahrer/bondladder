"""German texts: {English text as written in the code: German text}.

Edit here, then run `python manage.py compile_translations` (writes locale/de/LC_MESSAGES/django.po and .mo).
Texts with %(name)s placeholders come from {% blocktranslate %} or gettext(...) % {...}: keep the placeholders.
A test (core.tests.TranslationCoverageTests) fails if a text marked for translation has no German entry.
"""

TRANSLATIONS = {'My goals': 'Meine Ziele',
 'Investment strategy': 'Anlagestrategie',
 'This month': 'Dieser Monat',
 '%(n)s to confirm': '%(n)s zu bestätigen',
 'Advertiser portal': 'Werbeportal',
 'Admin panel': 'Admin-Bereich',
 'How it works': "So funktioniert's",
 'For banks': 'Für Banken',
 'Language': 'Sprache',
 'Account menu, %(name)s': 'Account, %(name)s',
 'Advertiser': 'Werbekunde',
 'Staff': 'Mitarbeiter',
 'Appearance': 'Darstellung',
 'Light': 'Hell',
 'Dark': 'Dunkel',
 'System': 'System',
 'Test tools': 'Test-Werkzeuge',
 'Date': 'Datum',
 'Set date': 'Datum setzen',
 'Back to today': 'Zurück zu heute',
 'Delete all confirmations, investments and statuses of this account? Goals, budget and settings stay.': 'Alle '
                                                                                                         'Bestätigungen, '
                                                                                                         'Anlagen '
                                                                                                         'und Status '
                                                                                                         'dieses '
                                                                                                         'Kontos '
                                                                                                         'löschen? '
                                                                                                         'Ziele, '
                                                                                                         'Budget und '
                                                                                                         'Einstellungen '
                                                                                                         'bleiben '
                                                                                                         'erhalten.',
 "Reset this account's progress": 'Fortschritt dieses Kontos zurücksetzen',
 'Log out': 'Abmelden',
 'Log in': 'Anmelden',
 'Get started': 'Loslegen',
 'Simulated date:': 'Simuliertes Datum:',
 '(for testing, only you see it)': '(zum Testen, nur für dich sichtbar)',
 'Goal-based bond ladders for savers of every age.': 'Zielbasierte Zinstreppen für Sparer jeden Alters.',
 'Product': 'Produkt',
 'Partners': 'Partner',
 'Project': 'Projekt',
 'University demo, running locally only. Not investment advice. Rates and offers shown are illustrative. Sponsored offers are labelled “Anzeige · Sponsored” and never influence the calculated ladder.': 'Uni-Demo, '
                                                                                                                                                                                                          'läuft '
                                                                                                                                                                                                          'nur '
                                                                                                                                                                                                          'lokal. '
                                                                                                                                                                                                          'Keine '
                                                                                                                                                                                                          'Anlageberatung. '
                                                                                                                                                                                                          'Zinsen '
                                                                                                                                                                                                          'und '
                                                                                                                                                                                                          'Angebote '
                                                                                                                                                                                                          'sind '
                                                                                                                                                                                                          'beispielhaft. '
                                                                                                                                                                                                          'Gesponserte '
                                                                                                                                                                                                          'Angebote '
                                                                                                                                                                                                          'sind '
                                                                                                                                                                                                          'als '
                                                                                                                                                                                                          '„Anzeige '
                                                                                                                                                                                                          '· '
                                                                                                                                                                                                          'Sponsored“ '
                                                                                                                                                                                                          'gekennzeichnet '
                                                                                                                                                                                                          'und '
                                                                                                                                                                                                          'beeinflussen '
                                                                                                                                                                                                          'die '
                                                                                                                                                                                                          'berechnete '
                                                                                                                                                                                                          'Zinstreppe '
                                                                                                                                                                                                          'nie.',
 'Goals': 'Ziele',
 'Budget': 'Budget',
 'Summary': 'Übersicht',
 'Investment universe': 'Anlageuniversum',
 'Investment plan': 'Anlageplan',
 'Settings & taxes': 'Einstellungen & Steuern',
 'How we rank': 'So erstellen wir dein Portfolio',
 'Any time': 'Jederzeit',
 'by %(d)s': 'bis %(d)s',
 'Suggested for you': 'Vorschlag für dich',
 "About two months of your fixed costs, kept in call money so you can reach it any time. It protects your other goals: an unexpected bill won't force you to sell early.": 'Etwa '
                                                                                                                                                                           'zwei '
                                                                                                                                                                           'Monate '
                                                                                                                                                                           'deiner '
                                                                                                                                                                           'Fixkosten, '
                                                                                                                                                                           'auf '
                                                                                                                                                                           'dem '
                                                                                                                                                                           'Tagesgeld '
                                                                                                                                                                           'jederzeit '
                                                                                                                                                                           'verfügbar. '
                                                                                                                                                                           'Das '
                                                                                                                                                                           'schützt '
                                                                                                                                                                           'deine '
                                                                                                                                                                           'anderen '
                                                                                                                                                                           'Ziele: '
                                                                                                                                                                           'Eine '
                                                                                                                                                                           'unerwartete '
                                                                                                                                                                           'Rechnung '
                                                                                                                                                                           'zwingt '
                                                                                                                                                                           'dich '
                                                                                                                                                                           'nicht, '
                                                                                                                                                                           'vorzeitig '
                                                                                                                                                                           'zu '
                                                                                                                                                                           'verkaufen.',
 'Liquid': 'Liquide',
 'Add to my goals': 'Zu meinen Zielen hinzufügen',
 'Adjust': 'Anpassen',
 'No thanks': 'Nein danke',
 'What are you saving for?': 'Wofür sparst du?',
 'Add as many goals as you like. You can change them at any time.': 'Füge so viele Ziele hinzu, wie du möchtest. Du '
                                                                    'kannst sie jederzeit ändern.',
 'Describe it': 'Beschreiben',
 'Add manually': 'Manuell hinzufügen',
 'Start dictation': 'Diktat starten',
 'Dictation language': 'Sprache für das Diktat',
 "Dictation uses your browser's speech service: Chrome sends the audio to Google, Safari to Apple. Zinstreppe never receives audio. Prefer not to? Use your system dictation instead (macOS: press Fn twice, Windows: Win+H).": 'Das '
                                                                                                                                                                                                                                'Diktat '
                                                                                                                                                                                                                                'nutzt '
                                                                                                                                                                                                                                'den '
                                                                                                                                                                                                                                'Sprachdienst '
                                                                                                                                                                                                                                'deines '
                                                                                                                                                                                                                                'Browsers: '
                                                                                                                                                                                                                                'Chrome '
                                                                                                                                                                                                                                'sendet '
                                                                                                                                                                                                                                'die '
                                                                                                                                                                                                                                'Aufnahme '
                                                                                                                                                                                                                                'an '
                                                                                                                                                                                                                                'Google, '
                                                                                                                                                                                                                                'Safari '
                                                                                                                                                                                                                                'an '
                                                                                                                                                                                                                                'Apple. '
                                                                                                                                                                                                                                'Zinstreppe '
                                                                                                                                                                                                                                'erhält '
                                                                                                                                                                                                                                'nie '
                                                                                                                                                                                                                                'Audio. '
                                                                                                                                                                                                                                'Lieber '
                                                                                                                                                                                                                                'nicht? '
                                                                                                                                                                                                                                'Nutze '
                                                                                                                                                                                                                                'stattdessen '
                                                                                                                                                                                                                                'die '
                                                                                                                                                                                                                                'Diktierfunktion '
                                                                                                                                                                                                                                'deines '
                                                                                                                                                                                                                                'Systems '
                                                                                                                                                                                                                                '(macOS: '
                                                                                                                                                                                                                                'zweimal '
                                                                                                                                                                                                                                'Fn '
                                                                                                                                                                                                                                'drücken, '
                                                                                                                                                                                                                                'Windows: '
                                                                                                                                                                                                                                'Win+H).',
 "Voice input isn't available in this browser. You can use your system dictation instead (macOS: press Fn twice, Windows: Win+H).": 'Spracheingabe '
                                                                                                                                    'ist '
                                                                                                                                    'in '
                                                                                                                                    'diesem '
                                                                                                                                    'Browser '
                                                                                                                                    'nicht '
                                                                                                                                    'verfügbar. '
                                                                                                                                    'Du '
                                                                                                                                    'kannst '
                                                                                                                                    'die '
                                                                                                                                    'Diktierfunktion '
                                                                                                                                    'deines '
                                                                                                                                    'Systems '
                                                                                                                                    'nutzen '
                                                                                                                                    '(macOS: '
                                                                                                                                    'zweimal '
                                                                                                                                    'Fn '
                                                                                                                                    'drücken, '
                                                                                                                                    'Windows: '
                                                                                                                                    'Win+H).',
 'Save description': 'Beschreibung speichern',
 'Soon, AI will turn this into goal proposals for you to approve.': 'Bald macht eine KI daraus Zielvorschläge, die '
                                                                    'du bestätigen kannst.',
 'Edit': 'Bearbeiten',
 'Delete': 'Löschen',
 'Edit “%(name)s”': '„%(name)s“ bearbeiten',
 'Add another goal': 'Weiteres Ziel hinzufügen',
 'Add your first goal': 'Füge dein erstes Ziel hinzu',
 'Save changes': 'Änderungen speichern',
 'Add goal': 'Ziel hinzufügen',
 'Cancel': 'Abbrechen',
 'Your description': 'Deine Beschreibung',
 'Which liquidity?': 'Welche Liquidität?',
 'Liquid:': 'Liquide:',
 'call money only, e.g. an emergency buffer.': 'nur Tagesgeld, z. B. ein Notgroschen.',
 'Semi-liquid:': 'Teilweise liquide:',
 "no fixed deposits, since they typically can't be ended early.": 'kein Festgeld, da es meist nicht vorzeitig '
                                                                  'kündbar ist.',
 'Locked:': 'Gebunden:',
 'all instruments, held to maturity. Usually the best rates.': 'alle Anlagen, bis zur Fälligkeit gehalten. Meist die '
                                                               'besten Zinsen.',
 'Continue to budget →': 'Weiter zum Budget →',
 'How much can you save?': 'Wie viel kannst du sparen?',
 'Enter it yourself, or let us estimate it from a bank export.': 'Gib es selbst ein oder lass es aus einem '
                                                                 'Kontoauszug schätzen.',
 'Monthly savings & money available now': 'Monatliche Sparrate & verfügbares Geld',
 'Based on your bank export (estimate €%(x)s/month).': 'Basierend auf deinem Kontoauszug (Schätzung €%(x)s/Monat).',
 'Save budget': 'Budget speichern',
 'Not sure how much?': 'Unsicher, wie viel?',
 'Upload a CSV or Excel export of your current account. We categorise your transactions and estimate your free cash flow. You decide how much of it to save.': 'Lade '
                                                                                                                                                               'einen '
                                                                                                                                                               'CSV- '
                                                                                                                                                               'oder '
                                                                                                                                                               'Excel-Export '
                                                                                                                                                               'deines '
                                                                                                                                                               'Girokontos '
                                                                                                                                                               'hoch. '
                                                                                                                                                               'Wir '
                                                                                                                                                               'kategorisieren '
                                                                                                                                                               'deine '
                                                                                                                                                               'Umsätze '
                                                                                                                                                               'und '
                                                                                                                                                               'schätzen '
                                                                                                                                                               'deinen '
                                                                                                                                                               'freien '
                                                                                                                                                               'Cashflow. '
                                                                                                                                                               'Du '
                                                                                                                                                               'entscheidest, '
                                                                                                                                                               'wie '
                                                                                                                                                               'viel '
                                                                                                                                                               'davon '
                                                                                                                                                               'du '
                                                                                                                                                               'sparst.',
 'Last estimate:': 'Letzte Schätzung:',
 'month': 'Monat',
 '(range €%(lo)s – €%(hi)s, %(n)s months)': '(Spanne €%(lo)s – €%(hi)s, %(n)s Monate)',
 'Estimate from bank export': 'Aus Kontoauszug schätzen',
 'Delete my bank data': 'Meine Bankdaten löschen',
 'Planned payments': 'Geplante Zahlungen',
 'Expected one-off money in or out, e.g. a bonus or a holiday. Add recurring items once per date.': 'Erwartete '
                                                                                                    'einmalige Ein- '
                                                                                                    'oder '
                                                                                                    'Auszahlungen, '
                                                                                                    'z. B. ein Bonus '
                                                                                                    'oder ein '
                                                                                                    'Urlaub. '
                                                                                                    'Wiederkehrende '
                                                                                                    'Posten einmal '
                                                                                                    'pro Termin '
                                                                                                    'eintragen.',
 'What': 'Was',
 'Amount': 'Betrag',
 'uncertain': 'unsicher',
 'happened': 'erledigt',
 "didn't happen": 'nicht erledigt',
 'please confirm': 'bitte bestätigen',
 'No planned payments yet.': 'Noch keine geplanten Zahlungen.',
 'Add a planned payment': 'Geplante Zahlung hinzufügen',
 'Certain': 'Sicher',
 "Untick if it might not happen (e.g. a bonus that isn't promised).": 'Haken entfernen, falls sie ausfallen könnte '
                                                                      '(z. B. ein nicht zugesagter Bonus).',
 'Add payment': 'Zahlung hinzufügen',
 '← Back to goals': '← Zurück zu den Zielen',
 'Continue →': 'Weiter →',
 'Your goals at a glance': 'Deine Ziele im Überblick',
 'Monthly savings': 'Monatliche Sparrate',
 'Money available now': 'Jetzt verfügbares Geld',
 '← Back to budget': '← Zurück zum Budget',
 'Reality check': 'Realitätscheck',
 'Are your goals on track?': 'Sind deine Ziele auf Kurs?',
 'Good news: your savings alone cover every goal on time. But money that just sits in a current account earns nothing, and inflation slowly eats into it. Our ladder optimizer puts each euro into insured deposits, Bunds or maturity ETFs that pay out exactly when you need them, so your goals are reached with money to spare.': 'Gute '
                                                                                                                                                                                                                                                                                                                                      'Nachricht: '
                                                                                                                                                                                                                                                                                                                                      'Deine '
                                                                                                                                                                                                                                                                                                                                      'Ersparnisse '
                                                                                                                                                                                                                                                                                                                                      'allein '
                                                                                                                                                                                                                                                                                                                                      'decken '
                                                                                                                                                                                                                                                                                                                                      'jedes '
                                                                                                                                                                                                                                                                                                                                      'Ziel '
                                                                                                                                                                                                                                                                                                                                      'rechtzeitig. '
                                                                                                                                                                                                                                                                                                                                      'Aber '
                                                                                                                                                                                                                                                                                                                                      'Geld '
                                                                                                                                                                                                                                                                                                                                      'auf '
                                                                                                                                                                                                                                                                                                                                      'dem '
                                                                                                                                                                                                                                                                                                                                      'Girokonto '
                                                                                                                                                                                                                                                                                                                                      'bringt '
                                                                                                                                                                                                                                                                                                                                      'nichts, '
                                                                                                                                                                                                                                                                                                                                      'und '
                                                                                                                                                                                                                                                                                                                                      'die '
                                                                                                                                                                                                                                                                                                                                      'Inflation '
                                                                                                                                                                                                                                                                                                                                      'zehrt '
                                                                                                                                                                                                                                                                                                                                      'daran. '
                                                                                                                                                                                                                                                                                                                                      'Unser '
                                                                                                                                                                                                                                                                                                                                      'Zinstreppen-Optimierer '
                                                                                                                                                                                                                                                                                                                                      'legt '
                                                                                                                                                                                                                                                                                                                                      'jeden '
                                                                                                                                                                                                                                                                                                                                      'Euro '
                                                                                                                                                                                                                                                                                                                                      'in '
                                                                                                                                                                                                                                                                                                                                      'gesicherte '
                                                                                                                                                                                                                                                                                                                                      'Einlagen, '
                                                                                                                                                                                                                                                                                                                                      'Bundesanleihen '
                                                                                                                                                                                                                                                                                                                                      'oder '
                                                                                                                                                                                                                                                                                                                                      'Laufzeit-ETFs '
                                                                                                                                                                                                                                                                                                                                      'an, '
                                                                                                                                                                                                                                                                                                                                      'die '
                                                                                                                                                                                                                                                                                                                                      'genau '
                                                                                                                                                                                                                                                                                                                                      'dann '
                                                                                                                                                                                                                                                                                                                                      'auszahlen, '
                                                                                                                                                                                                                                                                                                                                      'wenn '
                                                                                                                                                                                                                                                                                                                                      'du '
                                                                                                                                                                                                                                                                                                                                      'das '
                                                                                                                                                                                                                                                                                                                                      'Geld '
                                                                                                                                                                                                                                                                                                                                      'brauchst. '
                                                                                                                                                                                                                                                                                                                                      'So '
                                                                                                                                                                                                                                                                                                                                      'erreichst '
                                                                                                                                                                                                                                                                                                                                      'du '
                                                                                                                                                                                                                                                                                                                                      'deine '
                                                                                                                                                                                                                                                                                                                                      'Ziele '
                                                                                                                                                                                                                                                                                                                                      'mit '
                                                                                                                                                                                                                                                                                                                                      'Puffer.',
 'Saving on your own, <strong>%(short)s of %(total)s goals are short by €%(gap)s</strong> in total.': 'Wenn du nur '
                                                                                                      'sparst, '
                                                                                                      'fehlen bei '
                                                                                                      '<strong>%(short)s '
                                                                                                      'von %(total)s '
                                                                                                      'Zielen '
                                                                                                      'insgesamt '
                                                                                                      '€%(gap)s</strong>.',
 "That's the honest picture without interest. Our ladder optimizer makes every euro work towards a date: it locks in rates with deposits, Bunds and maturity ETFs that pay out just in time. Interest can close part of the gap, and the optimizer shows exactly what else would get you there, like a slightly later date or a few euros more per month.": 'Das '
                                                                                                                                                                                                                                                                                                                                                            'ist '
                                                                                                                                                                                                                                                                                                                                                            'das '
                                                                                                                                                                                                                                                                                                                                                            'ehrliche '
                                                                                                                                                                                                                                                                                                                                                            'Bild '
                                                                                                                                                                                                                                                                                                                                                            'ohne '
                                                                                                                                                                                                                                                                                                                                                            'Zinsen. '
                                                                                                                                                                                                                                                                                                                                                            'Unser '
                                                                                                                                                                                                                                                                                                                                                            'Optimierer '
                                                                                                                                                                                                                                                                                                                                                            'lässt '
                                                                                                                                                                                                                                                                                                                                                            'jeden '
                                                                                                                                                                                                                                                                                                                                                            'Euro '
                                                                                                                                                                                                                                                                                                                                                            'auf '
                                                                                                                                                                                                                                                                                                                                                            'ein '
                                                                                                                                                                                                                                                                                                                                                            'Datum '
                                                                                                                                                                                                                                                                                                                                                            'hinarbeiten: '
                                                                                                                                                                                                                                                                                                                                                            'Er '
                                                                                                                                                                                                                                                                                                                                                            'sichert '
                                                                                                                                                                                                                                                                                                                                                            'Zinsen '
                                                                                                                                                                                                                                                                                                                                                            'mit '
                                                                                                                                                                                                                                                                                                                                                            'Einlagen, '
                                                                                                                                                                                                                                                                                                                                                            'Bundesanleihen '
                                                                                                                                                                                                                                                                                                                                                            'und '
                                                                                                                                                                                                                                                                                                                                                            'Laufzeit-ETFs, '
                                                                                                                                                                                                                                                                                                                                                            'die '
                                                                                                                                                                                                                                                                                                                                                            'rechtzeitig '
                                                                                                                                                                                                                                                                                                                                                            'auszahlen. '
                                                                                                                                                                                                                                                                                                                                                            'Zinsen '
                                                                                                                                                                                                                                                                                                                                                            'können '
                                                                                                                                                                                                                                                                                                                                                            'einen '
                                                                                                                                                                                                                                                                                                                                                            'Teil '
                                                                                                                                                                                                                                                                                                                                                            'der '
                                                                                                                                                                                                                                                                                                                                                            'Lücke '
                                                                                                                                                                                                                                                                                                                                                            'schließen, '
                                                                                                                                                                                                                                                                                                                                                            'und '
                                                                                                                                                                                                                                                                                                                                                            'der '
                                                                                                                                                                                                                                                                                                                                                            'Optimierer '
                                                                                                                                                                                                                                                                                                                                                            'zeigt '
                                                                                                                                                                                                                                                                                                                                                            'genau, '
                                                                                                                                                                                                                                                                                                                                                            'was '
                                                                                                                                                                                                                                                                                                                                                            'sonst '
                                                                                                                                                                                                                                                                                                                                                            'hilft, '
                                                                                                                                                                                                                                                                                                                                                            'etwa '
                                                                                                                                                                                                                                                                                                                                                            'ein '
                                                                                                                                                                                                                                                                                                                                                            'etwas '
                                                                                                                                                                                                                                                                                                                                                            'späteres '
                                                                                                                                                                                                                                                                                                                                                            'Datum '
                                                                                                                                                                                                                                                                                                                                                            'oder '
                                                                                                                                                                                                                                                                                                                                                            'ein '
                                                                                                                                                                                                                                                                                                                                                            'paar '
                                                                                                                                                                                                                                                                                                                                                            'Euro '
                                                                                                                                                                                                                                                                                                                                                            'mehr '
                                                                                                                                                                                                                                                                                                                                                            'im '
                                                                                                                                                                                                                                                                                                                                                            'Monat.',
 'Goal': 'Ziel',
 'Needed': 'Benötigt',
 'Covered by saving alone': 'Durch Sparen allein gedeckt',
 'Status': 'Status',
 'On track': 'Auf Kurs',
 'Short €%(x)s': 'Fehlen €%(x)s',
 "Planned payment “%(label)s” on %(d)s isn't covered by your savings.": 'Die geplante Zahlung „%(label)s“ am %(d)s '
                                                                        'ist durch deine Ersparnisse nicht gedeckt.',
 'Rough check: no interest, goals funded by priority, then by date.': 'Grobe Prüfung: ohne Zinsen, Ziele nach '
                                                                      'Priorität, dann nach Datum finanziert.',
 'Build your investment strategy →': 'Anlagestrategie erstellen →',
 'Confirm what happened and do what your plan says now. Your plan always starts from what really happened.': 'Bestätige, '
                                                                                                             'was '
                                                                                                             'passiert '
                                                                                                             'ist, '
                                                                                                             'und '
                                                                                                             'erledige, '
                                                                                                             'was '
                                                                                                             'dein '
                                                                                                             'Plan '
                                                                                                             'jetzt '
                                                                                                             'vorsieht. '
                                                                                                             'Dein '
                                                                                                             'Plan '
                                                                                                             'startet '
                                                                                                             'immer '
                                                                                                             'von '
                                                                                                             'dem, '
                                                                                                             'was '
                                                                                                             'wirklich '
                                                                                                             'passiert '
                                                                                                             'ist.',
 'Cash available now': 'Jetzt verfügbares Geld',
 '€%(a)s confirmed + €%(b)s payouts to confirm': '€%(a)s bestätigt + €%(b)s Auszahlungen zu bestätigen',
 'current account and call money': 'Girokonto und Tagesgeld',
 'correct': 'korrigieren',
 'Invested': 'Angelegt',
 '%(n)s investment(s) you hold': '%(n)s Anlage(n) in deinem Besitz',
 'To confirm': 'Zu bestätigen',
 'see below': 'siehe unten',
 'all up to date': 'alles aktuell',
 'Nothing to confirm. Come back after your next saving date (€%(x)s a month).': 'Nichts zu bestätigen. Schau nach '
                                                                                'deinem nächsten Spartermin wieder '
                                                                                'vorbei (€%(x)s im Monat).',
 'Monthly check-in': 'Monatlicher Check-in',
 'Did you put your savings aside?': 'Hast du deine Sparrate zurückgelegt?',
 "Your plan expects €%(x)s a month. Enter what you actually moved to savings (0 if nothing); it's added to your cash balance.": 'Dein '
                                                                                                                                'Plan '
                                                                                                                                'rechnet '
                                                                                                                                'mit '
                                                                                                                                '€%(x)s '
                                                                                                                                'im '
                                                                                                                                'Monat. '
                                                                                                                                'Trag '
                                                                                                                                'ein, '
                                                                                                                                'was '
                                                                                                                                'du '
                                                                                                                                'wirklich '
                                                                                                                                'gespart '
                                                                                                                                'hast '
                                                                                                                                '(0, '
                                                                                                                                'wenn '
                                                                                                                                'nichts); '
                                                                                                                                'es '
                                                                                                                                'wird '
                                                                                                                                'deinem '
                                                                                                                                'Guthaben '
                                                                                                                                'gutgeschrieben.',
 'due %(x)s': 'fällig %(x)s',
 'Confirm': 'Bestätigen',
 'Money in': 'Geldeingang',
 'Payment': 'Zahlung',
 'planned for %(x)s': 'geplant für %(x)s',
 'Did “%(label)s” arrive?': 'Ist „%(label)s“ eingegangen?',
 'Did you pay “%(label)s”?': 'Hast du „%(label)s“ bezahlt?',
 'On': 'Am',
 'Yes, add to my cash': 'Ja, meinem Guthaben gutschreiben',
 'Yes, take from my cash': 'Ja, von meinem Guthaben abziehen',
 "It didn't happen": 'Ist nicht passiert',
 'Moved to a later date?': 'Auf später verschoben?',
 'Delete it and add it again': 'Lösche sie und trag sie neu ein',
 'with the new date.': 'mit dem neuen Datum.',
 'Matured': 'Fällig geworden',
 'Did %(name)s (%(issuer)s) pay out?': 'Hat %(name)s (%(issuer)s) ausgezahlt?',
 'Until you confirm, your plan already counts the expected €%(x)s as cash.': 'Bis zu deiner Bestätigung zählt dein '
                                                                             'Plan die erwarteten €%(x)s bereits als '
                                                                             'Guthaben.',
 'Amount received': 'Erhaltener Betrag',
 'Confirm payout': 'Auszahlung bestätigen',
 'from %(x)s': 'ab %(x)s',
 'Did you use the money for “%(name)s”?': 'Hast du das Geld für „%(name)s“ verwendet?',
 'Until then your plan keeps the money available.': 'Bis dahin hält dein Plan das Geld verfügbar.',
 'Amount used': 'Verwendeter Betrag',
 'Yes, goal done': 'Ja, Ziel erreicht',
 'Not yet: change the date': 'Noch nicht: Datum ändern',
 'To do now': 'Jetzt zu tun',
 'Nothing to buy today.': 'Heute ist nichts zu kaufen.',
 "See what's coming up below.": 'Was demnächst ansteht, siehst du unten.',
 'Buy': 'Kaufen',
 'For': 'Für',
 'Rate': 'Zins',
 'Matures': 'Fällig',
 'I did this →': 'Erledigt →',
 'Keep in call money (no need to confirm, it counts as cash):': 'Auf dem Tagesgeld lassen (keine Bestätigung nötig, '
                                                                'zählt als Guthaben):',
 'Coming up': 'Demnächst',
 'next 45 days': 'nächste 45 Tage',
 'Your investments': 'Deine Anlagen',
 'Add an investment you already have': 'Bestehende Anlage hinzufügen',
 'Investment': 'Anlage',
 'Payout': 'Auszahlung',
 'via %(a)s': 'über %(a)s',
 'no goal': 'kein Ziel',
 'None yet. When you buy what your plan proposes, click “I did this”: the plan then treats it as fixed.': 'Noch '
                                                                                                          'keine. '
                                                                                                          'Wenn du '
                                                                                                          'kaufst, '
                                                                                                          'was dein '
                                                                                                          'Plan '
                                                                                                          'vorschlägt, '
                                                                                                          'klick auf '
                                                                                                          '„Erledigt“: '
                                                                                                          'Der Plan '
                                                                                                          'behandelt '
                                                                                                          'es dann '
                                                                                                          'als fest.',
 'History': 'Verlauf',
 '%(n)s confirmation(s) since %(d)s': '%(n)s Bestätigung(en) seit %(d)s',
 'Cash': 'Guthaben',
 'Undo': 'Rückgängig',
 'Older confirmations are included in the amount you entered on %(d)s.': 'Ältere Bestätigungen sind in dem Betrag '
                                                                         'enthalten, den du am %(d)s eingegeben '
                                                                         'hast.',
 'Record an investment': 'Anlage erfassen',
 'You bought it: record it': 'Gekauft? Dann erfasse es',
 'Prefilled from your plan. Change anything that differs from what you actually bought.': 'Aus deinem Plan '
                                                                                          'vorausgefüllt. Ändere '
                                                                                          'alles, was von deinem '
                                                                                          'tatsächlichen Kauf '
                                                                                          'abweicht.',
 'A fixed deposit, Bund or target-maturity ETF. Call money counts as cash: enter it on the budget page instead.': 'Ein '
                                                                                                                  'Festgeld, '
                                                                                                                  'eine '
                                                                                                                  'Bundesanleihe '
                                                                                                                  'oder '
                                                                                                                  'ein '
                                                                                                                  'Laufzeit-ETF. '
                                                                                                                  'Tagesgeld '
                                                                                                                  'zählt '
                                                                                                                  'als '
                                                                                                                  'Guthaben: '
                                                                                                                  'trag '
                                                                                                                  'es '
                                                                                                                  'stattdessen '
                                                                                                                  'auf '
                                                                                                                  'der '
                                                                                                                  'Budget-Seite '
                                                                                                                  'ein.',
 'Saving takes the amount from your cash balance. You can undo it on “This month”.': 'Beim Speichern wird der Betrag '
                                                                                     'von deinem Guthaben abgezogen. '
                                                                                     'Unter „Dieser Monat“ kannst du '
                                                                                     'es rückgängig machen.',
 'Save investment': 'Anlage speichern',
 'Goal “%(name)s” saved.': 'Ziel „%(name)s“ gespeichert.',
 'Add another one or continue.': 'Füge ein weiteres hinzu oder mach weiter.',
 'Goal “%(name)s” deleted.': 'Ziel „%(name)s“ gelöscht.',
 '“%(name)s” added to your goals.': '„%(name)s“ zu deinen Zielen hinzugefügt.',
 'Suggestion “%(name)s” dismissed.': 'Vorschlag „%(name)s“ verworfen.',
 'Description deleted.': 'Beschreibung gelöscht.',
 'Add at least one goal first.': 'Füge zuerst mindestens ein Ziel hinzu.',
 'Budget saved.': 'Budget gespeichert.',
 'Planned payment added.': 'Geplante Zahlung hinzugefügt.',
 'Planned payment not saved:': 'Geplante Zahlung nicht gespeichert:',
 'Planned payment deleted.': 'Geplante Zahlung gelöscht.',
 'Set up your goals and budget first; the investment strategy builds on them.': 'Leg zuerst deine Ziele und dein '
                                                                                'Budget fest; die Anlagestrategie '
                                                                                'baut darauf auf.',
 'Investment universe saved.': 'Anlageuniversum gespeichert.',
 'Your ladder has been recalculated.': 'Deine Zinstreppe wurde neu berechnet.',
 'No yield curve in the product data.': 'Keine Zinsstrukturkurve in den Produktdaten.',
 'Yield curve reset to the official data.': 'Zinsstrukturkurve auf die offiziellen Daten zurückgesetzt.',
 'Curve not saved:': 'Kurve nicht gespeichert:',
 'Your ladder uses the official yield curve.': 'Deine Zinstreppe nutzt die offizielle Zinsstrukturkurve.',
 'Your yield curve is saved.': 'Deine Zinsstrukturkurve ist gespeichert.',
 'Settings saved.': 'Einstellungen gespeichert.',
 'Set up your goals and budget first.': 'Leg zuerst deine Ziele und dein Budget fest.',
 'Check-in saved (%(n)s month(s)). Your plan starts from the new balance.': 'Check-in gespeichert (%(n)s Monat(e)). '
                                                                            'Dein Plan startet vom neuen Guthaben.',
 '“%(label)s” marked as not happened.': '„%(label)s“ als nicht erfolgt markiert.',
 'Please enter the amount and the date.': 'Bitte Betrag und Datum eingeben.',
 '“%(label)s”: €%(amount)s added to your cash balance.': '„%(label)s“: €%(amount)s deinem Guthaben gutgeschrieben.',
 '“%(label)s”: €%(amount)s taken from your cash balance.': '„%(label)s“: €%(amount)s von deinem Guthaben abgezogen.',
 'Recorded: €%(amount)s in %(name)s. Your plan now treats it as fixed and takes the money from your cash balance.': 'Erfasst: '
                                                                                                                    '€%(amount)s '
                                                                                                                    'in '
                                                                                                                    '%(name)s. '
                                                                                                                    'Dein '
                                                                                                                    'Plan '
                                                                                                                    'behandelt '
                                                                                                                    'die '
                                                                                                                    'Anlage '
                                                                                                                    'jetzt '
                                                                                                                    'als '
                                                                                                                    'fest '
                                                                                                                    'und '
                                                                                                                    'zieht '
                                                                                                                    'das '
                                                                                                                    'Geld '
                                                                                                                    'von '
                                                                                                                    'deinem '
                                                                                                                    'Guthaben '
                                                                                                                    'ab.',
 '€%(amount)s from %(name)s added to your cash balance.': '€%(amount)s aus %(name)s deinem Guthaben gutgeschrieben.',
 'Congratulations: “%(name)s” is done. €%(amount)s taken from your cash balance.': 'Glückwunsch: „%(name)s“ ist '
                                                                                   'erreicht. €%(amount)s von deinem '
                                                                                   'Guthaben abgezogen.',
 'Undone: %(label)s.': 'Rückgängig gemacht: %(label)s.',
 "Back to today's date.": 'Zurück zum heutigen Datum.',
 'Please choose a date.': 'Bitte ein Datum wählen.',
 'Simulated date: %(d)s. Only you see it; “Back to today” ends it.': 'Simuliertes Datum: %(d)s. Nur du siehst es; '
                                                                     '„Zurück zu heute“ beendet es.',
 'Progress reset: confirmations, investments and statuses are deleted. Tracking starts again from today.': 'Fortschritt '
                                                                                                           'zurückgesetzt: '
                                                                                                           'Bestätigungen, '
                                                                                                           'Anlagen '
                                                                                                           'und '
                                                                                                           'Status '
                                                                                                           'sind '
                                                                                                           'gelöscht. '
                                                                                                           'Das '
                                                                                                           'Tracking '
                                                                                                           'beginnt '
                                                                                                           'ab heute '
                                                                                                           'neu.',
 'Liquid – I need access within a few days at any time': 'Liquide – ich brauche jederzeit innerhalb weniger Tage '
                                                         'Zugriff',
 'Semi-liquid – I might need it before the earliest date': 'Teilweise liquide – ich brauche es vielleicht vor dem '
                                                           'frühesten Datum',
 "Locked – I won't touch it before the earliest date": 'Gebunden – ich rühre es vor dem frühesten Datum nicht an',
 'Essential': 'Unverzichtbar',
 'Important': 'Wichtig',
 'Nice to have': 'Wäre schön',
 'Manual': 'Manuell',
 'AI proposal': 'KI-Vorschlag',
 'Suggested from bank export': 'Aus dem Kontoauszug vorgeschlagen',
 'Proposed': 'Vorgeschlagen',
 'Active': 'Aktiv',
 'Achieved': 'Erreicht',
 'amount (€)': 'Betrag (€)',
 'Could you need the money earlier? Leave empty if not.': 'Könntest du das Geld früher brauchen? Sonst leer lassen.',
 'When do you need it at the latest? Optional only for liquid goals.': 'Wann brauchst du es spätestens? Nur bei '
                                                                       'liquiden Zielen optional.',
 'Only liquid goals (like an emergency buffer) can do without a date.': 'Nur liquide Ziele (wie ein Notgroschen) '
                                                                        'kommen ohne Datum aus.',
 'The date must not be in the past.': 'Das Datum darf nicht in der Vergangenheit liegen.',
 'The earliest date must not be after the target date.': 'Das früheste Datum darf nicht nach dem Zieldatum liegen.',
 '“%(name)s” is more than %(years)s years away. Zinstreppe is built for 1–5 year goals.': '„%(name)s“ liegt mehr als '
                                                                                          '%(years)s Jahre entfernt. '
                                                                                          'Zinstreppe ist für Ziele '
                                                                                          'in 1–5 Jahren gedacht.',
 'Entered manually': 'Manuell eingegeben',
 'Estimated from bank export': 'Aus dem Kontoauszug geschätzt',
 'monthly savings (€)': 'monatliche Sparrate (€)',
 'How much you can put aside each month.': 'Wie viel du jeden Monat zurücklegen kannst.',
 'money available now (€)': 'jetzt verfügbares Geld (€)',
 'Savings in your current account or call money that you want to use for your goals (not money already in fixed deposits, Bunds or ETFs).': 'Erspartes '
                                                                                                                                            'auf '
                                                                                                                                            'dem '
                                                                                                                                            'Girokonto '
                                                                                                                                            'oder '
                                                                                                                                            'Tagesgeld, '
                                                                                                                                            'das '
                                                                                                                                            'du '
                                                                                                                                            'für '
                                                                                                                                            'deine '
                                                                                                                                            'Ziele '
                                                                                                                                            'nutzen '
                                                                                                                                            'willst '
                                                                                                                                            '(nicht '
                                                                                                                                            'Geld, '
                                                                                                                                            'das '
                                                                                                                                            'schon '
                                                                                                                                            'in '
                                                                                                                                            'Festgeld, '
                                                                                                                                            'Bundesanleihen '
                                                                                                                                            'oder '
                                                                                                                                            'ETFs '
                                                                                                                                            'steckt).',
 'Money in (e.g. bonus, tax refund)': 'Geldeingang (z. B. Bonus, Steuererstattung)',
 'Money out (e.g. holiday, deposit)': 'Ausgabe (z. B. Urlaub, Kaution)',
 'Planned': 'Geplant',
 'Happened': 'Erfolgt',
 "Didn't happen": 'Nicht erfolgt',
 'certain': 'sicher',
 "Untick if this might not happen (e.g. a bonus that isn't promised). Essential goals and planned payments never rely on uncertain income.": 'Haken '
                                                                                                                                             'entfernen, '
                                                                                                                                             'falls '
                                                                                                                                             'sie '
                                                                                                                                             'ausfallen '
                                                                                                                                             'könnte '
                                                                                                                                             '(z. '
                                                                                                                                             'B. '
                                                                                                                                             'ein '
                                                                                                                                             'nicht '
                                                                                                                                             'zugesagter '
                                                                                                                                             'Bonus). '
                                                                                                                                             'Unverzichtbare '
                                                                                                                                             'Ziele '
                                                                                                                                             'und '
                                                                                                                                             'geplante '
                                                                                                                                             'Zahlungen '
                                                                                                                                             'verlassen '
                                                                                                                                             'sich '
                                                                                                                                             'nie '
                                                                                                                                             'auf '
                                                                                                                                             'unsichere '
                                                                                                                                             'Einnahmen.',
 'Planned payments lie in the future.': 'Geplante Zahlungen liegen in der Zukunft.',
 '[{month, income, fixed, variable, savings, fcf, by_category}]': '[{month, income, fixed, variable, savings, fcf, '
                                                                  'by_category}]',
 'No preference (cheapest wins)': 'Keine Präferenz (günstigste gewinnt)',
 'Accumulating': 'Thesaurierend',
 'Distributing': 'Ausschüttend',
 'minimum country rating': 'Mindest-Länderrating',
 'Deposits only in countries rated at least this (S&P). ETFs: average rating.': 'Einlagen nur in Ländern mit '
                                                                                'mindestens diesem Rating (S&P). '
                                                                                'ETFs: Durchschnittsrating.',
 'minimum rung (€)': 'Mindestbetrag je Stufe (€)',
 'Smaller amounts stay in call money.': 'Kleinere Beträge bleiben auf dem Tagesgeld.',
 'maximum number of accounts': 'maximale Anzahl Konten',
 'Your existing brokers plus new accounts the plan opens. Empty = no limit.': 'Deine bestehenden Broker plus neue '
                                                                              'Konten, die der Plan eröffnet. Leer = '
                                                                              'keine Grenze.',
 'new-account hurdle (€)': 'Hürde für neue Konten (€)',
 "Propose a new account only if it earns at least this much more over the rung's life.": 'Ein neues Konto nur '
                                                                                         'vorschlagen, wenn es über '
                                                                                         'die Laufzeit mindestens so '
                                                                                         'viel mehr bringt.',
 'ETF share class': 'ETF-Anteilsklasse',
 'only products where the tax is deducted automatically': 'nur Produkte mit automatischem Steuerabzug',
 "Leaves out deposits at banks that don't withhold German tax. You'd otherwise declare that interest in your tax return (Anlage KAP).": 'Lässt '
                                                                                                                                        'Einlagen '
                                                                                                                                        'bei '
                                                                                                                                        'Banken '
                                                                                                                                        'weg, '
                                                                                                                                        'die '
                                                                                                                                        'keine '
                                                                                                                                        'deutsche '
                                                                                                                                        'Steuer '
                                                                                                                                        'einbehalten. '
                                                                                                                                        'Diese '
                                                                                                                                        'Zinsen '
                                                                                                                                        'müsstest '
                                                                                                                                        'du '
                                                                                                                                        'sonst '
                                                                                                                                        'in '
                                                                                                                                        'der '
                                                                                                                                        'Steuererklärung '
                                                                                                                                        'angeben '
                                                                                                                                        '(Anlage '
                                                                                                                                        'KAP).',
 'Rates stay as today': 'Zinsen bleiben wie heute',
 "Rates implied by today's market": 'Vom heutigen Markt implizierte Zinsen',
 'rates for future investments': 'Zinsen für künftige Anlagen',
 'yield curve': 'Zinsstrukturkurve',
 'Flat tax (Abgeltungsteuer)': 'Abgeltungsteuer',
 'Income below the basic allowance (NV certificate): no tax': 'Einkommen unter dem Grundfreibetrag '
                                                              '(NV-Bescheinigung): keine Steuer',
 'Lower personal rate (Günstigerprüfung in the tax return)': 'Niedrigerer persönlicher Steuersatz (Günstigerprüfung '
                                                             'in der Steuererklärung)',
 "saver's allowance (€ per year)": 'Sparerpauschbetrag (€ pro Jahr)',
 '€1,000 – single': '€1.000 – ledig',
 '€2,000 – married, joint assessment': '€2.000 – verheiratet, Zusammenveranlagung',
 'allowance already used elsewhere (€ per year)': 'anderswo schon genutzter Freibetrag (€ pro Jahr)',
 'e.g. interest or dividends from accounts outside this plan.': 'z. B. Zinsen oder Dividenden von Konten außerhalb '
                                                                'dieses Plans.',
 'church tax': 'Kirchensteuer',
 'None': 'Keine',
 '8 % (Bavaria, Baden-Württemberg)': '8 % (Bayern, Baden-Württemberg)',
 '9 % (other states)': '9 % (andere Bundesländer)',
 'how your capital income is taxed': 'wie deine Kapitalerträge besteuert werden',
 'estimated personal tax rate (%)': 'geschätzter persönlicher Steuersatz (%)',
 'I file a tax return': 'Ich mache eine Steuererklärung',
 'Enter your estimated personal rate for this option.': 'Gib für diese Option deinen geschätzten persönlichen '
                                                        'Steuersatz an.',
 "This can't be more than your allowance.": 'Das kann nicht mehr als dein Freibetrag sein.',
 'Open': 'Offen',
 'Paid out': 'Ausgezahlt',
 'A planned payment this money is set aside for': 'Eine geplante Zahlung, für die dieses Geld zurückgelegt ist',
 'product': 'Produkt',
 'bought via': 'gekauft über',
 'Bank, platform (e.g. Raisin) or broker': 'Bank, Plattform (z. B. Raisin) oder Broker',
 'amount invested (€)': 'angelegter Betrag (€)',
 'rate / yield (% p.a.)': 'Zins / Rendite (% p. a.)',
 'bought on': 'gekauft am',
 'matures on': 'fällig am',
 'expected payout at maturity (€)': 'erwartete Auszahlung bei Fälligkeit (€)',
 'Principal plus interest you get back at maturity, before tax.': 'Kapital plus Zinsen, die du bei Fälligkeit '
                                                                  'zurückbekommst, vor Steuern.',
 'tax deducted automatically': 'Steuer wird automatisch abgezogen',
 'The maturity must be after the purchase date.': 'Die Fälligkeit muss nach dem Kaufdatum liegen.',
 "That's less than half the amount invested: please check.": 'Das ist weniger als die Hälfte des angelegten Betrags: '
                                                             'bitte prüfen.',
 'Monthly saving': 'Monatliche Sparrate',
 'Investment bought': 'Anlage gekauft',
 'Investment paid out': 'Anlage ausgezahlt',
 'Goal: money used': 'Ziel: Geld verwendet',
 'When it happened': 'Wann es passiert ist',
 'Signed: money in > 0, money out < 0': 'Mit Vorzeichen: Eingang > 0, Ausgang < 0',
 'Check-ins: the saving date this confirms': 'Check-ins: der Spartermin, den dies bestätigt',
 'Call money': 'Tagesgeld',
 'Fixed deposit': 'Festgeld',
 'Bund': 'Bundesanleihe',
 'Target-maturity ETF': 'Laufzeit-ETF',
 'Money-market ETF': 'Geldmarkt-ETF',
 "e.g. Master's degree": 'z. B. Masterstudium',
 'Name': 'Name',
 'Amount (€)': 'Betrag (€)',
 'Target date': 'Zieldatum',
 'Earliest date': 'Frühestes Datum',
 'Liquidity': 'Liquidität',
 'Priority': 'Priorität',
 "Describe what you're saving for": 'Beschreibe, wofür du sparst',
 "e.g. I want to start my Master's in autumn 2028 and need about €8,000 by then. I'd also like a used car around 2030 and always keep €2,000 for emergencies.": 'z. '
                                                                                                                                                                'B. '
                                                                                                                                                                'Ich '
                                                                                                                                                                'möchte '
                                                                                                                                                                'im '
                                                                                                                                                                'Herbst '
                                                                                                                                                                '2028 '
                                                                                                                                                                'meinen '
                                                                                                                                                                'Master '
                                                                                                                                                                'beginnen '
                                                                                                                                                                'und '
                                                                                                                                                                'brauche '
                                                                                                                                                                'bis '
                                                                                                                                                                'dahin '
                                                                                                                                                                'etwa '
                                                                                                                                                                '€8.000. '
                                                                                                                                                                'Außerdem '
                                                                                                                                                                'hätte '
                                                                                                                                                                'ich '
                                                                                                                                                                'gern '
                                                                                                                                                                'um '
                                                                                                                                                                '2030 '
                                                                                                                                                                'einen '
                                                                                                                                                                'Gebrauchtwagen '
                                                                                                                                                                'und '
                                                                                                                                                                'immer '
                                                                                                                                                                '€2.000 '
                                                                                                                                                                'als '
                                                                                                                                                                'Notgroschen.',
 'e.g. Christmas bonus': 'z. B. Weihnachtsgeld',
 'Label': 'Bezeichnung',
 'Direction': 'Richtung',
 'Asset types': 'Anlagearten',
 'Countries for bank deposits': 'Länder für Bankeinlagen',
 'Minimum rating': 'Mindestrating',
 "S&P rating of the bank's country (deposits) or the fund's average rating (target-maturity ETFs). German Bunds are AAA.": 'S&P-Rating '
                                                                                                                           'des '
                                                                                                                           'Bank-Sitzlandes '
                                                                                                                           '(Einlagen) '
                                                                                                                           'oder '
                                                                                                                           'Durchschnittsrating '
                                                                                                                           'des '
                                                                                                                           'Fonds '
                                                                                                                           '(Laufzeit-ETFs). '
                                                                                                                           'Bundesanleihen '
                                                                                                                           'haben '
                                                                                                                           'AAA.',
 'Shift all by (bp)': 'Alles verschieben um (Bp)',
 'Basis points: 100 bp = 1 percentage point. Negative moves the curve down.': 'Basispunkte: 100 Bp = 1 Prozentpunkt. '
                                                                              'Negativ verschiebt die Kurve nach '
                                                                              'unten.',
 'At least −2 %%.': 'Mindestens −2 %%.',
 'At most 15 %%.': 'Höchstens 15 %%.',
 'Expected payout at maturity (€)': 'Erwartete Auszahlung bei Fälligkeit (€)',
 'Principal plus interest you get back, before tax. Leave empty to compute it from the rate (annual compounding).': 'Kapital '
                                                                                                                    'plus '
                                                                                                                    'Zinsen, '
                                                                                                                    'die '
                                                                                                                    'du '
                                                                                                                    'zurückbekommst, '
                                                                                                                    'vor '
                                                                                                                    'Steuern. '
                                                                                                                    'Leer '
                                                                                                                    'lassen, '
                                                                                                                    'um '
                                                                                                                    'sie '
                                                                                                                    'aus '
                                                                                                                    'dem '
                                                                                                                    'Zins '
                                                                                                                    'zu '
                                                                                                                    'berechnen '
                                                                                                                    '(jährliche '
                                                                                                                    'Verzinsung).',
 'For which goal': 'Für welches Ziel',
 'Type': 'Art',
 'Issuer': 'Emittent',
 'No goal (free money)': 'Kein Ziel (freies Geld)',
 'Always included: needed for short periods, small amounts and money waiting for a goal date.': 'Immer dabei: nötig '
                                                                                                'für kurze '
                                                                                                'Zeiträume, kleine '
                                                                                                'Beträge und Geld, '
                                                                                                'das auf ein '
                                                                                                'Zieldatum wartet.',
 'Fixed rate for a fixed term at an insured bank; usually no early exit.': 'Fester Zins für eine feste Laufzeit bei '
                                                                           'einer abgesicherten Bank; meist nicht '
                                                                           'vorzeitig kündbar.',
 'German government bonds, bought at a broker and held to maturity.': 'Deutsche Staatsanleihen, über einen Broker '
                                                                      'gekauft und bis zur Fälligkeit gehalten.',
 'Bond funds that pay out and close in a set year.': 'Anleihefonds, die in einem festen Jahr auszahlen und '
                                                     'schließen.',
 'Funds that earn roughly the ECB overnight rate (€STR); sold any day.': 'Fonds, die etwa den EZB-Tagesgeldsatz '
                                                                         '(€STR) erhalten; täglich verkaufbar.',
 'AA range': 'AA-Bereich',
 'A range': 'A-Bereich',
 'BBB and below': 'BBB und darunter',
 'Austria': 'Österreich',
 'Belgium': 'Belgien',
 'Bulgaria': 'Bulgarien',
 'Cyprus': 'Zypern',
 'Czechia': 'Tschechien',
 'Germany': 'Deutschland',
 'Denmark': 'Dänemark',
 'Estonia': 'Estland',
 'Spain': 'Spanien',
 'Finland': 'Finnland',
 'France': 'Frankreich',
 'Greece': 'Griechenland',
 'Croatia': 'Kroatien',
 'Hungary': 'Ungarn',
 'Ireland': 'Irland',
 'Italy': 'Italien',
 'Liechtenstein': 'Liechtenstein',
 'Lithuania': 'Litauen',
 'Luxembourg': 'Luxemburg',
 'Latvia': 'Lettland',
 'Malta': 'Malta',
 'Netherlands': 'Niederlande',
 'Norway': 'Norwegen',
 'Poland': 'Polen',
 'Portugal': 'Portugal',
 'Romania': 'Rumänien',
 'Sweden': 'Schweden',
 'Slovenia': 'Slowenien',
 'Slovakia': 'Slowakei',
 'Choose what the optimizer may invest in. Offers outside your universe are never proposed.': 'Lege fest, worin der '
                                                                                              'Optimierer anlegen '
                                                                                              'darf. Angebote '
                                                                                              'außerhalb deines '
                                                                                              'Universums werden nie '
                                                                                              'vorgeschlagen.',
 'No product data loaded': 'Keine Produktdaten geladen',
 'Restart the app with the launcher, or run': 'Starte die App mit dem Launcher neu oder führe aus:',
 'Save and recalculate': 'Speichern und neu berechnen',
 '%(n)s offers': '%(n)s Angebote',
 'Safety & tax': 'Sicherheit & Steuern',
 'What your goals can use': 'Was deine Ziele nutzen können',
 'nothing': 'nichts',
 '%(a)s of %(b)s eligible countries included': '%(a)s von %(b)s zulässigen Ländern ausgewählt',
 "The bank's country decides the deposit insurance. Interest on cash at your broker always counts (all brokers in our data are German). Countries below your minimum rating are left out anyway.": 'Das '
                                                                                                                                                                                                   'Sitzland '
                                                                                                                                                                                                   'der '
                                                                                                                                                                                                   'Bank '
                                                                                                                                                                                                   'bestimmt '
                                                                                                                                                                                                   'die '
                                                                                                                                                                                                   'Einlagensicherung. '
                                                                                                                                                                                                   'Zinsen '
                                                                                                                                                                                                   'auf '
                                                                                                                                                                                                   'Guthaben '
                                                                                                                                                                                                   'bei '
                                                                                                                                                                                                   'deinem '
                                                                                                                                                                                                   'Broker '
                                                                                                                                                                                                   'zählen '
                                                                                                                                                                                                   'immer '
                                                                                                                                                                                                   '(alle '
                                                                                                                                                                                                   'Broker '
                                                                                                                                                                                                   'in '
                                                                                                                                                                                                   'unseren '
                                                                                                                                                                                                   'Daten '
                                                                                                                                                                                                   'sind '
                                                                                                                                                                                                   'deutsch). '
                                                                                                                                                                                                   'Länder '
                                                                                                                                                                                                   'unter '
                                                                                                                                                                                                   'deinem '
                                                                                                                                                                                                   'Mindestrating '
                                                                                                                                                                                                   'fallen '
                                                                                                                                                                                                   'ohnehin '
                                                                                                                                                                                                   'weg.',
 'Select all': 'Alle auswählen',
 'Select none': 'Keine auswählen',
 'below your minimum rating': 'unter deinem Mindestrating',
 'Rates for future investments': 'Zinsen für künftige Anlagen',
 "Money you invest later needs an assumption about future rates. Today's offers always keep their quoted rates.": 'Geld, '
                                                                                                                  'das '
                                                                                                                  'du '
                                                                                                                  'später '
                                                                                                                  'anlegst, '
                                                                                                                  'braucht '
                                                                                                                  'eine '
                                                                                                                  'Annahme '
                                                                                                                  'über '
                                                                                                                  'künftige '
                                                                                                                  'Zinsen. '
                                                                                                                  'Heutige '
                                                                                                                  'Angebote '
                                                                                                                  'behalten '
                                                                                                                  'immer '
                                                                                                                  'ihren '
                                                                                                                  'angegebenen '
                                                                                                                  'Zins.',
 "Each maturity keeps today's yield. A cautious, common benchmark.": 'Jede Laufzeit behält ihre heutige Rendite. Ein '
                                                                     'vorsichtiger, gängiger Vergleichsmaßstab.',
 "Forward rates implied by today's yield curve. Include a term premium, so they tend to overstate future rates.": 'Terminzinsen, '
                                                                                                                  'die '
                                                                                                                  'sich '
                                                                                                                  'aus '
                                                                                                                  'der '
                                                                                                                  'heutigen '
                                                                                                                  'Zinsstrukturkurve '
                                                                                                                  'ergeben. '
                                                                                                                  'Sie '
                                                                                                                  'enthalten '
                                                                                                                  'eine '
                                                                                                                  'Laufzeitprämie '
                                                                                                                  'und '
                                                                                                                  'überschätzen '
                                                                                                                  'künftige '
                                                                                                                  'Zinsen '
                                                                                                                  'daher '
                                                                                                                  'eher.',
 'expected after tax · %(a)s/%(b)s on track': 'erwartet nach Steuern · %(a)s/%(b)s auf Kurs',
 'short €%(x)s': 'es fehlen €%(x)s',
 "What's the difference?": 'Was ist der Unterschied?',
 "A forward rate is the rate for a future period that today's yield curve implies.": 'Ein Terminzins ist der Zins '
                                                                                     'für einen künftigen Zeitraum, '
                                                                                     'den die heutige '
                                                                                     'Zinsstrukturkurve impliziert.',
 "On your curve the 2-year rate is %(z2)s %% and the 1-year rate %(z1)s %% (zero rates). Investing for 1 year and then again for 1 year earns the same as investing for 2 years only if the second year pays %(f)s %%: the 1-year rate in one year implied by today's prices (no-arbitrage).": 'Auf '
                                                                                                                                                                                                                                                                                               'deiner '
                                                                                                                                                                                                                                                                                               'Kurve '
                                                                                                                                                                                                                                                                                               'liegt '
                                                                                                                                                                                                                                                                                               'der '
                                                                                                                                                                                                                                                                                               '2-Jahres-Zins '
                                                                                                                                                                                                                                                                                               'bei '
                                                                                                                                                                                                                                                                                               '%(z2)s '
                                                                                                                                                                                                                                                                                               '%% '
                                                                                                                                                                                                                                                                                               'und '
                                                                                                                                                                                                                                                                                               'der '
                                                                                                                                                                                                                                                                                               '1-Jahres-Zins '
                                                                                                                                                                                                                                                                                               'bei '
                                                                                                                                                                                                                                                                                               '%(z1)s '
                                                                                                                                                                                                                                                                                               '%% '
                                                                                                                                                                                                                                                                                               '(Nullkuponzinsen). '
                                                                                                                                                                                                                                                                                               'Zweimal '
                                                                                                                                                                                                                                                                                               'ein '
                                                                                                                                                                                                                                                                                               'Jahr '
                                                                                                                                                                                                                                                                                               'anzulegen '
                                                                                                                                                                                                                                                                                               'bringt '
                                                                                                                                                                                                                                                                                               'nur '
                                                                                                                                                                                                                                                                                               'dann '
                                                                                                                                                                                                                                                                                               'so '
                                                                                                                                                                                                                                                                                               'viel '
                                                                                                                                                                                                                                                                                               'wie '
                                                                                                                                                                                                                                                                                               'zwei '
                                                                                                                                                                                                                                                                                               'Jahre '
                                                                                                                                                                                                                                                                                               'am '
                                                                                                                                                                                                                                                                                               'Stück, '
                                                                                                                                                                                                                                                                                               'wenn '
                                                                                                                                                                                                                                                                                               'das '
                                                                                                                                                                                                                                                                                               'zweite '
                                                                                                                                                                                                                                                                                               'Jahr '
                                                                                                                                                                                                                                                                                               '%(f)s '
                                                                                                                                                                                                                                                                                               '%% '
                                                                                                                                                                                                                                                                                               'zahlt: '
                                                                                                                                                                                                                                                                                               'der '
                                                                                                                                                                                                                                                                                               '1-Jahres-Zins '
                                                                                                                                                                                                                                                                                               'in '
                                                                                                                                                                                                                                                                                               'einem '
                                                                                                                                                                                                                                                                                               'Jahr, '
                                                                                                                                                                                                                                                                                               'den '
                                                                                                                                                                                                                                                                                               'die '
                                                                                                                                                                                                                                                                                               'heutigen '
                                                                                                                                                                                                                                                                                               'Preise '
                                                                                                                                                                                                                                                                                               'implizieren '
                                                                                                                                                                                                                                                                                               '(Arbitragefreiheit).',
 'Under the expectations hypothesis it would equal the expected future rate; research finds that forwards also contain a term premium, extra pay for tying money up longer (Fama & Bliss 1987; Campbell & Shiller 1991; Cochrane & Piazzesi 2005). “Rates stay as today” is the random-walk benchmark, hard to beat at short horizons (Diebold & Li 2006 beat it only at 6–12 months).': 'Nach '
                                                                                                                                                                                                                                                                                                                                                                                         'der '
                                                                                                                                                                                                                                                                                                                                                                                         'Erwartungshypothese '
                                                                                                                                                                                                                                                                                                                                                                                         'entspräche '
                                                                                                                                                                                                                                                                                                                                                                                         'er '
                                                                                                                                                                                                                                                                                                                                                                                         'dem '
                                                                                                                                                                                                                                                                                                                                                                                         'erwarteten '
                                                                                                                                                                                                                                                                                                                                                                                         'künftigen '
                                                                                                                                                                                                                                                                                                                                                                                         'Zins; '
                                                                                                                                                                                                                                                                                                                                                                                         'empirisch '
                                                                                                                                                                                                                                                                                                                                                                                         'enthalten '
                                                                                                                                                                                                                                                                                                                                                                                         'Terminzinsen '
                                                                                                                                                                                                                                                                                                                                                                                         'aber '
                                                                                                                                                                                                                                                                                                                                                                                         'auch '
                                                                                                                                                                                                                                                                                                                                                                                         'eine '
                                                                                                                                                                                                                                                                                                                                                                                         'Laufzeitprämie, '
                                                                                                                                                                                                                                                                                                                                                                                         'einen '
                                                                                                                                                                                                                                                                                                                                                                                         'Aufschlag '
                                                                                                                                                                                                                                                                                                                                                                                         'für '
                                                                                                                                                                                                                                                                                                                                                                                         'längere '
                                                                                                                                                                                                                                                                                                                                                                                         'Bindung '
                                                                                                                                                                                                                                                                                                                                                                                         '(Fama '
                                                                                                                                                                                                                                                                                                                                                                                         '& '
                                                                                                                                                                                                                                                                                                                                                                                         'Bliss '
                                                                                                                                                                                                                                                                                                                                                                                         '1987; '
                                                                                                                                                                                                                                                                                                                                                                                         'Campbell '
                                                                                                                                                                                                                                                                                                                                                                                         '& '
                                                                                                                                                                                                                                                                                                                                                                                         'Shiller '
                                                                                                                                                                                                                                                                                                                                                                                         '1991; '
                                                                                                                                                                                                                                                                                                                                                                                         'Cochrane '
                                                                                                                                                                                                                                                                                                                                                                                         '& '
                                                                                                                                                                                                                                                                                                                                                                                         'Piazzesi '
                                                                                                                                                                                                                                                                                                                                                                                         '2005). '
                                                                                                                                                                                                                                                                                                                                                                                         '„Zinsen '
                                                                                                                                                                                                                                                                                                                                                                                         'bleiben '
                                                                                                                                                                                                                                                                                                                                                                                         'wie '
                                                                                                                                                                                                                                                                                                                                                                                         'heute“ '
                                                                                                                                                                                                                                                                                                                                                                                         'ist '
                                                                                                                                                                                                                                                                                                                                                                                         'der '
                                                                                                                                                                                                                                                                                                                                                                                         'Random-Walk-Maßstab, '
                                                                                                                                                                                                                                                                                                                                                                                         'auf '
                                                                                                                                                                                                                                                                                                                                                                                         'kurze '
                                                                                                                                                                                                                                                                                                                                                                                         'Sicht '
                                                                                                                                                                                                                                                                                                                                                                                         'schwer '
                                                                                                                                                                                                                                                                                                                                                                                         'zu '
                                                                                                                                                                                                                                                                                                                                                                                         'schlagen '
                                                                                                                                                                                                                                                                                                                                                                                         '(Diebold '
                                                                                                                                                                                                                                                                                                                                                                                         '& '
                                                                                                                                                                                                                                                                                                                                                                                         'Li '
                                                                                                                                                                                                                                                                                                                                                                                         '2006 '
                                                                                                                                                                                                                                                                                                                                                                                         'schlagen '
                                                                                                                                                                                                                                                                                                                                                                                         'ihn '
                                                                                                                                                                                                                                                                                                                                                                                         'nur '
                                                                                                                                                                                                                                                                                                                                                                                         'bei '
                                                                                                                                                                                                                                                                                                                                                                                         '6–12 '
                                                                                                                                                                                                                                                                                                                                                                                         'Monaten).',
 'Every product keeps its spread: a deposit paying 0.4 pp above the Bund curve today is assumed to do so later as well. Goals are funded with just enough money, so a better assumption mostly shows up as a smaller shortfall or money not needed for goals.': 'Jedes '
                                                                                                                                                                                                                                                                'Produkt '
                                                                                                                                                                                                                                                                'behält '
                                                                                                                                                                                                                                                                'seinen '
                                                                                                                                                                                                                                                                'Aufschlag: '
                                                                                                                                                                                                                                                                'Eine '
                                                                                                                                                                                                                                                                'Einlage, '
                                                                                                                                                                                                                                                                'die '
                                                                                                                                                                                                                                                                'heute '
                                                                                                                                                                                                                                                                '0,4 '
                                                                                                                                                                                                                                                                'Prozentpunkte '
                                                                                                                                                                                                                                                                'über '
                                                                                                                                                                                                                                                                'der '
                                                                                                                                                                                                                                                                'Bundkurve '
                                                                                                                                                                                                                                                                'liegt, '
                                                                                                                                                                                                                                                                'tut '
                                                                                                                                                                                                                                                                'das '
                                                                                                                                                                                                                                                                'annahmegemäß '
                                                                                                                                                                                                                                                                'auch '
                                                                                                                                                                                                                                                                'später. '
                                                                                                                                                                                                                                                                'Ziele '
                                                                                                                                                                                                                                                                'werden '
                                                                                                                                                                                                                                                                'mit '
                                                                                                                                                                                                                                                                'gerade '
                                                                                                                                                                                                                                                                'genug '
                                                                                                                                                                                                                                                                'Geld '
                                                                                                                                                                                                                                                                'finanziert, '
                                                                                                                                                                                                                                                                'eine '
                                                                                                                                                                                                                                                                'günstigere '
                                                                                                                                                                                                                                                                'Annahme '
                                                                                                                                                                                                                                                                'zeigt '
                                                                                                                                                                                                                                                                'sich '
                                                                                                                                                                                                                                                                'also '
                                                                                                                                                                                                                                                                'vor '
                                                                                                                                                                                                                                                                'allem '
                                                                                                                                                                                                                                                                'als '
                                                                                                                                                                                                                                                                'kleinere '
                                                                                                                                                                                                                                                                'Lücke '
                                                                                                                                                                                                                                                                'oder '
                                                                                                                                                                                                                                                                'als '
                                                                                                                                                                                                                                                                'Geld, '
                                                                                                                                                                                                                                                                'das '
                                                                                                                                                                                                                                                                'für '
                                                                                                                                                                                                                                                                'Ziele '
                                                                                                                                                                                                                                                                'nicht '
                                                                                                                                                                                                                                                                'gebraucht '
                                                                                                                                                                                                                                                                'wird.',
 'Details on How we rank': 'Details unter „So erstellen wir dein Portfolio"',
 'Yield curve': 'Zinsstrukturkurve',
 'Edited by you': 'Von dir bearbeitet',
 'Official data': 'Offizielle Daten',
 'advanced': 'für Fortgeschrittene',
 "Future rates in your plan are derived from this curve. Your changes only affect rates from tomorrow on: today's offers keep their quoted rates.": 'Künftige '
                                                                                                                                                    'Zinsen '
                                                                                                                                                    'in '
                                                                                                                                                    'deinem '
                                                                                                                                                    'Plan '
                                                                                                                                                    'werden '
                                                                                                                                                    'aus '
                                                                                                                                                    'dieser '
                                                                                                                                                    'Kurve '
                                                                                                                                                    'abgeleitet. '
                                                                                                                                                    'Deine '
                                                                                                                                                    'Änderungen '
                                                                                                                                                    'wirken '
                                                                                                                                                    'erst '
                                                                                                                                                    'ab '
                                                                                                                                                    'morgen: '
                                                                                                                                                    'Heutige '
                                                                                                                                                    'Angebote '
                                                                                                                                                    'behalten '
                                                                                                                                                    'ihren '
                                                                                                                                                    'angegebenen '
                                                                                                                                                    'Zins.',
 "Call money, parked payouts and money-market ETFs earn the overnight rate €STR, so with “Rates implied by today's market” their path follows the €STR swap curve (dashed): sample values as of %(d)s, indicative quotes from a public website, not licensed market data. Your edits to the curve above shift it by the same amount.": 'Tagesgeld, '
                                                                                                                                                                                                                                                                                                                                       'geparkte '
                                                                                                                                                                                                                                                                                                                                       'Auszahlungen '
                                                                                                                                                                                                                                                                                                                                       'und '
                                                                                                                                                                                                                                                                                                                                       'Geldmarkt-ETFs '
                                                                                                                                                                                                                                                                                                                                       'verdienen '
                                                                                                                                                                                                                                                                                                                                       'den '
                                                                                                                                                                                                                                                                                                                                       'Tagesgeldsatz '
                                                                                                                                                                                                                                                                                                                                       '€STR. '
                                                                                                                                                                                                                                                                                                                                       'Mit '
                                                                                                                                                                                                                                                                                                                                       '„Vom '
                                                                                                                                                                                                                                                                                                                                       'heutigen '
                                                                                                                                                                                                                                                                                                                                       'Markt '
                                                                                                                                                                                                                                                                                                                                       'implizierte '
                                                                                                                                                                                                                                                                                                                                       'Zinsen“ '
                                                                                                                                                                                                                                                                                                                                       'folgt '
                                                                                                                                                                                                                                                                                                                                       'ihr '
                                                                                                                                                                                                                                                                                                                                       'Verlauf '
                                                                                                                                                                                                                                                                                                                                       'daher '
                                                                                                                                                                                                                                                                                                                                       'der '
                                                                                                                                                                                                                                                                                                                                       '€STR-Swapkurve '
                                                                                                                                                                                                                                                                                                                                       '(gestrichelt): '
                                                                                                                                                                                                                                                                                                                                       'Beispielwerte '
                                                                                                                                                                                                                                                                                                                                       'vom '
                                                                                                                                                                                                                                                                                                                                       '%(d)s, '
                                                                                                                                                                                                                                                                                                                                       'indikative '
                                                                                                                                                                                                                                                                                                                                       'Kurse '
                                                                                                                                                                                                                                                                                                                                       'einer '
                                                                                                                                                                                                                                                                                                                                       'öffentlichen '
                                                                                                                                                                                                                                                                                                                                       'Website, '
                                                                                                                                                                                                                                                                                                                                       'keine '
                                                                                                                                                                                                                                                                                                                                       'lizenzierten '
                                                                                                                                                                                                                                                                                                                                       'Marktdaten. '
                                                                                                                                                                                                                                                                                                                                       'Deine '
                                                                                                                                                                                                                                                                                                                                       'Änderungen '
                                                                                                                                                                                                                                                                                                                                       'an '
                                                                                                                                                                                                                                                                                                                                       'der '
                                                                                                                                                                                                                                                                                                                                       'Kurve '
                                                                                                                                                                                                                                                                                                                                       'oben '
                                                                                                                                                                                                                                                                                                                                       'verschieben '
                                                                                                                                                                                                                                                                                                                                       'sie '
                                                                                                                                                                                                                                                                                                                                       'um '
                                                                                                                                                                                                                                                                                                                                       'denselben '
                                                                                                                                                                                                                                                                                                                                       'Betrag.',
 'The official data is newer (%(d)s) than the data you edited. Apply your changes to the new data, or reset.': 'Die '
                                                                                                               'offiziellen '
                                                                                                               'Daten '
                                                                                                               'sind '
                                                                                                               'neuer '
                                                                                                               '(%(d)s) '
                                                                                                               'als '
                                                                                                               'die '
                                                                                                               'von '
                                                                                                               'dir '
                                                                                                               'bearbeiteten. '
                                                                                                               'Übertrage '
                                                                                                               'deine '
                                                                                                               'Änderungen '
                                                                                                               'auf '
                                                                                                               'die '
                                                                                                               'neuen '
                                                                                                               'Daten '
                                                                                                               'oder '
                                                                                                               'setze '
                                                                                                               'sie '
                                                                                                               'zurück.',
 'Spot rate (fitted, Nelson-Siegel)': 'Kassazins (angepasst, Nelson-Siegel)',
 'Entered yields': 'Eingegebene Renditen',
 'Official curve': 'Offizielle Kurve',
 '€STR swap curve (reference)': '€STR-Swapkurve (Referenz)',
 'Drag a point up or down, or type a value below. Then save.': 'Zieh einen Punkt nach oben oder unten oder tippe '
                                                               'unten einen Wert ein. Dann speichern.',
 'The yield curve has errors:': 'Die Zinsstrukturkurve hat Fehler:',
 'Maturity': 'Laufzeit',
 'Fitted': 'Angepasst',
 'Difference (bp)': 'Abweichung (Bp)',
 'O/N = overnight (%(s)s, ACT/360); other columns: par yields of Federal securities with annual coupons, in years. The fitted curve is smooth (Nelson-Siegel), so it misses single points slightly:': 'O/N '
                                                                                                                                                                                                      '= '
                                                                                                                                                                                                      'Tagesgeld '
                                                                                                                                                                                                      '(%(s)s, '
                                                                                                                                                                                                      'ACT/360); '
                                                                                                                                                                                                      'übrige '
                                                                                                                                                                                                      'Spalten: '
                                                                                                                                                                                                      'Par-Renditen '
                                                                                                                                                                                                      'von '
                                                                                                                                                                                                      'Bundeswertpapieren '
                                                                                                                                                                                                      'mit '
                                                                                                                                                                                                      'jährlichem '
                                                                                                                                                                                                      'Kupon, '
                                                                                                                                                                                                      'in '
                                                                                                                                                                                                      'Jahren. '
                                                                                                                                                                                                      'Die '
                                                                                                                                                                                                      'angepasste '
                                                                                                                                                                                                      'Kurve '
                                                                                                                                                                                                      'ist '
                                                                                                                                                                                                      'glatt '
                                                                                                                                                                                                      '(Nelson-Siegel) '
                                                                                                                                                                                                      'und '
                                                                                                                                                                                                      'verfehlt '
                                                                                                                                                                                                      'einzelne '
                                                                                                                                                                                                      'Punkte '
                                                                                                                                                                                                      'daher '
                                                                                                                                                                                                      'leicht:',
 'fit error': 'Anpassungsfehler',
 "That's a rough fit: check your values.": 'Das ist eine grobe Anpassung: Prüfe deine Werte.',
 'Apply my changes to the new data': 'Meine Änderungen auf die neuen Daten übertragen',
 'Reset to official data': 'Auf offizielle Daten zurücksetzen',
 'Your values are saved with “Save and recalculate” below.': 'Deine Werte werden mit „Speichern und neu berechnen“ '
                                                             'unten gespeichert.',
 'Your bond ladder': 'Deine Zinstreppe',
 'The optimizer needs a product snapshot. Restart the app with the launcher, or run': 'Der Optimierer braucht '
                                                                                      'Produktdaten. Starte die App '
                                                                                      'mit dem Launcher neu oder '
                                                                                      'führe aus:',
 'Comparison and analysis, <strong>not investment or tax advice</strong>.': 'Vergleich und Analyse, <strong>keine '
                                                                            'Anlage- oder Steuerberatung</strong>.',
 "Future investments use <strong>rates implied by today's market</strong> (forward rates; rates as of %(d)s). They include a term premium and are not a forecast.": 'Künftige '
                                                                                                                                                                    'Anlagen '
                                                                                                                                                                    'nutzen '
                                                                                                                                                                    '<strong>vom '
                                                                                                                                                                    'heutigen '
                                                                                                                                                                    'Markt '
                                                                                                                                                                    'implizierte '
                                                                                                                                                                    'Zinsen</strong> '
                                                                                                                                                                    '(Terminzinsen; '
                                                                                                                                                                    'Stand '
                                                                                                                                                                    '%(d)s). '
                                                                                                                                                                    'Sie '
                                                                                                                                                                    'enthalten '
                                                                                                                                                                    'eine '
                                                                                                                                                                    'Laufzeitprämie '
                                                                                                                                                                    'und '
                                                                                                                                                                    'sind '
                                                                                                                                                                    'keine '
                                                                                                                                                                    'Prognose.',
 'Based on your edited yield curve.': 'Auf Basis deiner bearbeiteten Zinsstrukturkurve.',
 "Base case: <strong>if today's rates stay unchanged</strong> (rates as of %(d)s), which is not a forecast.": 'Basisfall: '
                                                                                                              '<strong>wenn '
                                                                                                              'die '
                                                                                                              'heutigen '
                                                                                                              'Zinsen '
                                                                                                              'unverändert '
                                                                                                              'bleiben</strong> '
                                                                                                              '(Stand '
                                                                                                              '%(d)s), '
                                                                                                              'das '
                                                                                                              'ist '
                                                                                                              'keine '
                                                                                                              'Prognose.',
 'Goal amounts are nominal euros on the goal date (no inflation adjustment).': 'Zielbeträge sind nominale Euro zum '
                                                                               'Zieldatum (ohne '
                                                                               'Inflationsbereinigung).',
 'Change': 'Ändern',
 'Goals on track': 'Ziele auf Kurs',
 '≈ €%(x)s more per month for all': '≈ €%(x)s mehr pro Monat für alle',
 'New accounts needed': 'Neue Konten nötig',
 'Tax over the plan': 'Steuern über den Plan',
 'on €%(x)s interest': 'auf €%(x)s Zinsen',
 'show details': 'Details anzeigen',
 'Not needed for goals': 'Für Ziele nicht benötigt',
 'free money, see cash flows': 'freies Geld, siehe Cash Flows',
 "Running on the committed demo subset of the product data (a small sample). The full local snapshot isn't present on this machine.": 'Läuft '
                                                                                                                                      'mit '
                                                                                                                                      'der '
                                                                                                                                      'Demo-Teilmenge '
                                                                                                                                      'der '
                                                                                                                                      'Produktdaten '
                                                                                                                                      '(kleine '
                                                                                                                                      'Stichprobe). '
                                                                                                                                      'Der '
                                                                                                                                      'vollständige '
                                                                                                                                      'lokale '
                                                                                                                                      'Datenstand '
                                                                                                                                      'fehlt '
                                                                                                                                      'auf '
                                                                                                                                      'diesem '
                                                                                                                                      'Rechner.',
 'Planned payment': 'Geplante Zahlung',
 'on %(d)s': 'am %(d)s',
 'any time': 'jederzeit',
 'guaranteed <strong>€%(x)s</strong>': 'garantiert <strong>€%(x)s</strong>',
 'expected <strong>€%(x)s</strong> after tax': 'erwartet <strong>€%(x)s</strong> nach Steuern',
 'Guaranteed': 'Garantiert',
 'Ready %(d)s, floating interest counted at 0 %% (expected €%(x)s).': 'Bereit am %(d)s, variable Zinsen mit 0 %% '
                                                                      'angesetzt (erwartet €%(x)s).',
 'Locked in today €%(x)s': 'Heute fest gesichert €%(x)s',
 'If call-money rates fall 1 pp:': 'Falls Tagesgeldzinsen um 1 Prozentpunkt fallen:',
 'Funded by': 'Finanziert aus',
 'About <strong>€%(x)s more per month</strong> for this goal until %(d)s would close the gap, or move the date later.': 'Etwa '
                                                                                                                        '<strong>€%(x)s '
                                                                                                                        'mehr '
                                                                                                                        'pro '
                                                                                                                        'Monat</strong> '
                                                                                                                        'für '
                                                                                                                        'dieses '
                                                                                                                        'Ziel '
                                                                                                                        'bis '
                                                                                                                        '%(d)s '
                                                                                                                        'würden '
                                                                                                                        'die '
                                                                                                                        'Lücke '
                                                                                                                        'schließen, '
                                                                                                                        'oder '
                                                                                                                        'verschiebe '
                                                                                                                        'das '
                                                                                                                        'Datum.',
 'About <strong>€%(x)s more per month</strong> would close the gap.': 'Etwa <strong>€%(x)s mehr pro Monat</strong> '
                                                                      'würden die Lücke schließen.',
 'Buffer complete by %(d)s.': 'Notgroschen vollständig bis %(d)s.',
 'Table view (%(n)s rungs)': 'Tabellenansicht (%(n)s Stufen)',
 'When': 'Wann',
 'From': 'Aus',
 'Invest': 'Anlage',
 'Until': 'Bis',
 'Rate p.a.': 'Zins p. a.',
 'Value': 'Wert',
 'To the provider ↗': 'Zum Anbieter ↗',
 'Affiliate link': 'Affiliate-Link',
 'call money': 'Tagesgeld',
 're-invested': 'wiederangelegt',
 'daily access': 'täglich verfügbar',
 'Cash flows': 'Cash Flows',
 '€%(x)s not needed for your goals': '€%(x)s für deine Ziele nicht benötigt',
 'It stays with you: add a goal or keep it as extra savings.': 'Es bleibt bei dir: Füge ein Ziel hinzu oder behalte '
                                                               'es als zusätzliche Ersparnis.',
 'Cash-flow calendar': 'Zahlungskalender',
 '%(n)s entries: what to do when': '%(n)s Einträge: was wann zu tun ist',
 'What happens': 'Was passiert',
 'Source': 'Quelle',
 'Current account ledger': 'Girokonto-Verlauf',
 'must never go below zero:': 'darf nie unter null fallen:',
 'checked': 'geprüft',
 'it does, see warnings': 'tut es, siehe Warnungen',
 'Entry': 'Buchung',
 'Balance': 'Saldo',
 'Some provider links are affiliate links: we may earn a commission if you open an account. Links are added after the ranking and never change it. The method is greedy and makes no optimality claim; the order of goals can matter.': 'Einige '
                                                                                                                                                                                                                                        'Anbieter-Links '
                                                                                                                                                                                                                                        'sind '
                                                                                                                                                                                                                                        'Affiliate-Links: '
                                                                                                                                                                                                                                        'Wir '
                                                                                                                                                                                                                                        'erhalten '
                                                                                                                                                                                                                                        'eventuell '
                                                                                                                                                                                                                                        'eine '
                                                                                                                                                                                                                                        'Provision, '
                                                                                                                                                                                                                                        'wenn '
                                                                                                                                                                                                                                        'du '
                                                                                                                                                                                                                                        'ein '
                                                                                                                                                                                                                                        'Konto '
                                                                                                                                                                                                                                        'eröffnest. '
                                                                                                                                                                                                                                        'Links '
                                                                                                                                                                                                                                        'werden '
                                                                                                                                                                                                                                        'erst '
                                                                                                                                                                                                                                        'nach '
                                                                                                                                                                                                                                        'der '
                                                                                                                                                                                                                                        'Bewertung '
                                                                                                                                                                                                                                        'ergänzt '
                                                                                                                                                                                                                                        'und '
                                                                                                                                                                                                                                        'ändern '
                                                                                                                                                                                                                                        'sie '
                                                                                                                                                                                                                                        'nie. '
                                                                                                                                                                                                                                        'Das '
                                                                                                                                                                                                                                        'Verfahren '
                                                                                                                                                                                                                                        'ist '
                                                                                                                                                                                                                                        'gierig '
                                                                                                                                                                                                                                        '(greedy) '
                                                                                                                                                                                                                                        'und '
                                                                                                                                                                                                                                        'erhebt '
                                                                                                                                                                                                                                        'keinen '
                                                                                                                                                                                                                                        'Optimalitätsanspruch; '
                                                                                                                                                                                                                                        'die '
                                                                                                                                                                                                                                        'Reihenfolge '
                                                                                                                                                                                                                                        'der '
                                                                                                                                                                                                                                        'Ziele '
                                                                                                                                                                                                                                        'kann '
                                                                                                                                                                                                                                        'eine '
                                                                                                                                                                                                                                        'Rolle '
                                                                                                                                                                                                                                        'spielen.',
 '← Back to your goals': '← Zurück zu deinen Zielen',
 'Welcome back': 'Willkommen zurück',
 'Log in to see your goals or your advertiser portal.': 'Melde dich an, um deine Ziele oder dein Werbeportal zu '
                                                        'sehen.',
 'No account yet?': 'Noch kein Konto?',
 'Sign up': 'Registrieren',
 'Create your account': 'Erstelle dein Konto',
 'For savers. Banks get advertiser access from the platform team.': 'Für Sparer. Banken erhalten Werbezugang über '
                                                                    'das Plattform-Team.',
 'Create account': 'Konto erstellen',
 'These settings shape your ladder. You can change them any time.': 'Diese Einstellungen prägen deine Zinstreppe. Du '
                                                                    'kannst sie jederzeit ändern.',
 'Ladder': 'Zinstreppe',
 'Taxes': 'Steuern',
 'Used to estimate tax and to suggest how to split your exemption orders. Not tax advice.': 'Dient zur Schätzung der '
                                                                                            'Steuer und zur '
                                                                                            'Aufteilung deiner '
                                                                                            'Freistellungsaufträge. '
                                                                                            'Keine Steuerberatung.',
 'My brokers': 'Meine Broker',
 'Tick every broker you already have an account at; you can pick as many as you like. Every broker offers all Bunds and ETFs in our data and pays interest on cash. Securities are bought at the cheapest of your brokers; a new broker is only suggested if it clears your new-account hurdle.': 'Hake '
                                                                                                                                                                                                                                                                                                  'jeden '
                                                                                                                                                                                                                                                                                                  'Broker '
                                                                                                                                                                                                                                                                                                  'an, '
                                                                                                                                                                                                                                                                                                  'bei '
                                                                                                                                                                                                                                                                                                  'dem '
                                                                                                                                                                                                                                                                                                  'du '
                                                                                                                                                                                                                                                                                                  'schon '
                                                                                                                                                                                                                                                                                                  'ein '
                                                                                                                                                                                                                                                                                                  'Konto '
                                                                                                                                                                                                                                                                                                  'hast; '
                                                                                                                                                                                                                                                                                                  'beliebig '
                                                                                                                                                                                                                                                                                                  'viele '
                                                                                                                                                                                                                                                                                                  'sind '
                                                                                                                                                                                                                                                                                                  'möglich. '
                                                                                                                                                                                                                                                                                                  'Jeder '
                                                                                                                                                                                                                                                                                                  'Broker '
                                                                                                                                                                                                                                                                                                  'bietet '
                                                                                                                                                                                                                                                                                                  'alle '
                                                                                                                                                                                                                                                                                                  'Bundesanleihen '
                                                                                                                                                                                                                                                                                                  'und '
                                                                                                                                                                                                                                                                                                  'ETFs '
                                                                                                                                                                                                                                                                                                  'aus '
                                                                                                                                                                                                                                                                                                  'unseren '
                                                                                                                                                                                                                                                                                                  'Daten '
                                                                                                                                                                                                                                                                                                  'an '
                                                                                                                                                                                                                                                                                                  'und '
                                                                                                                                                                                                                                                                                                  'verzinst '
                                                                                                                                                                                                                                                                                                  'Guthaben. '
                                                                                                                                                                                                                                                                                                  'Wertpapiere '
                                                                                                                                                                                                                                                                                                  'werden '
                                                                                                                                                                                                                                                                                                  'beim '
                                                                                                                                                                                                                                                                                                  'günstigsten '
                                                                                                                                                                                                                                                                                                  'deiner '
                                                                                                                                                                                                                                                                                                  'Broker '
                                                                                                                                                                                                                                                                                                  'gekauft; '
                                                                                                                                                                                                                                                                                                  'ein '
                                                                                                                                                                                                                                                                                                  'neuer '
                                                                                                                                                                                                                                                                                                  'Broker '
                                                                                                                                                                                                                                                                                                  'wird '
                                                                                                                                                                                                                                                                                                  'nur '
                                                                                                                                                                                                                                                                                                  'vorgeschlagen, '
                                                                                                                                                                                                                                                                                                  'wenn '
                                                                                                                                                                                                                                                                                                  'er '
                                                                                                                                                                                                                                                                                                  'deine '
                                                                                                                                                                                                                                                                                                  'Hürde '
                                                                                                                                                                                                                                                                                                  'für '
                                                                                                                                                                                                                                                                                                  'neue '
                                                                                                                                                                                                                                                                                                  'Konten '
                                                                                                                                                                                                                                                                                                  'überwindet.',
 'Account': 'Konto',
 'Broker': 'Broker',
 'Fees (order)': 'Gebühren (Order)',
 'Interest on cash': 'Zinsen auf Guthaben',
 'Exemption order set there (€)': 'Dort erteilter Freistellungsauftrag (€)',
 'not verified': 'nicht geprüft',
 'some conditions are sample values': 'einige Konditionen sind Beispielwerte',
 'free from €%(x)s, else': 'ab €%(x)s kostenlos, sonst',
 'up to €%(x)s': 'bis €%(x)s',
 'No call-money offer is left in your universe. Money waiting for a goal date would then sit in your current account at 0 %%. Allow more countries, a lower rating or deposits without automatic tax deduction.': 'In '
                                                                                                                                                                                                                  'deinem '
                                                                                                                                                                                                                  'Universum '
                                                                                                                                                                                                                  'ist '
                                                                                                                                                                                                                  'kein '
                                                                                                                                                                                                                  'Tagesgeld-Angebot '
                                                                                                                                                                                                                  'mehr '
                                                                                                                                                                                                                  'übrig. '
                                                                                                                                                                                                                  'Geld, '
                                                                                                                                                                                                                  'das '
                                                                                                                                                                                                                  'auf '
                                                                                                                                                                                                                  'ein '
                                                                                                                                                                                                                  'Zieldatum '
                                                                                                                                                                                                                  'wartet, '
                                                                                                                                                                                                                  'läge '
                                                                                                                                                                                                                  'dann '
                                                                                                                                                                                                                  'zu '
                                                                                                                                                                                                                  '0 '
                                                                                                                                                                                                                  '%% '
                                                                                                                                                                                                                  'auf '
                                                                                                                                                                                                                  'dem '
                                                                                                                                                                                                                  'Girokonto. '
                                                                                                                                                                                                                  'Erlaube '
                                                                                                                                                                                                                  'mehr '
                                                                                                                                                                                                                  'Länder, '
                                                                                                                                                                                                                  'ein '
                                                                                                                                                                                                                  'niedrigeres '
                                                                                                                                                                                                                  'Rating '
                                                                                                                                                                                                                  'oder '
                                                                                                                                                                                                                  'Einlagen '
                                                                                                                                                                                                                  'ohne '
                                                                                                                                                                                                                  'automatischen '
                                                                                                                                                                                                                  'Steuerabzug.',
 'Your value (%%)': 'Dein Wert (%%)',
 'All asset types': 'Alle Anlagearten',
 'Without %(types)s': 'Ohne %(types)s',
 'rating %(r)s or better': 'Rating %(r)s oder besser',
 '%(n)s country/countries excluded': '%(n)s Land/Länder ausgeschlossen',
 'only automatic tax deduction': 'nur automatischer Steuerabzug',
 'money available now': 'jetzt verfügbares Geld',
 'monthly savings': 'monatliche Sparrate',
 'already invested': 'bereits angelegt',
 '← Back to the investment plan': '← Zurück zum Anlageplan',
 'Close': 'Schließen',
 'Apply': 'Anwenden',
 '“Apply” shows the shifted curve in the chart and the table first.': '„Anwenden“ zeigt die verschobene Kurve zuerst im Diagramm und in der Tabelle.',
 'Shifted by %s bp in total, not saved yet.': 'Insgesamt um %s bp verschoben, noch nicht gespeichert.',
 'Interest you earn': 'Deine Zinserträge',
 'after fees and tax, on €%(x)s set aside for your goals': 'nach Gebühren und Steuern, auf €%(x)s für deine Ziele',
 '%(bp)s bp, ECB-style': '%(bp)s bp, wie EZB-Schritt',
 '%(bp)s bp, all maturities': '%(bp)s bp, alle Laufzeiten',
 '2-year rate in your scenario': '2-Jahres-Zins in deinem Szenario',
 '3-month rate': '3-Monats-Zins',
 '3-month rate in your scenario': '3-Monats-Zins in deinem Szenario',
 '5-year rate': '5-Jahres-Zins',
 'A scenario is <strong>your assumption, not a forecast</strong>, and the results are a calculation, <strong>not investment advice</strong>.': 'Ein Szenario ist <strong>deine Annahme, keine Prognose</strong>, und die Ergebnisse sind eine Berechnung, <strong>keine Anlageberatung</strong>.',
 'Advanced: change the whole yield curve from a date': 'Für Fortgeschrittene: die ganze Zinskurve ab einem Datum ändern',
 'All maturities equally': 'Alle Laufzeiten gleich',
 'Assumption: the average bank passed on only about 0.1, the best offers more. No data on best offers.': 'Annahme: Die durchschnittliche Bank gab nur etwa 0,1 weiter, die besten Angebote mehr. Für Bestangebote gibt es keine Daten.',
 'At most 10 years ahead.': 'Höchstens 10 Jahre in der Zukunft.',
 'Bunds and ETFs are market prices and follow a move fully. 0.5 means a bank passes on half of it.': 'Bundeswertpapiere und ETFs sind Marktpreise und folgen einer Zinsänderung voll. 0,5 heißt: Eine Bank gibt die Hälfte weiter.',
 'Call money follows by': 'Tagesgeld folgt mit',
 'Change (bp)': 'Änderung (bp)',
 'Change after tax': 'Änderung nach Steuern',
 'Current plan': 'Aktueller Plan',
 'Curve change from': 'Kurvenänderung ab',
 'Difference': 'Unterschied',
 'ECB-style (mostly short rates)': 'Wie EZB-Schritt (vor allem kurze Zinsen)',
 'Each figure: money left over (+) or missing (−) on your goal dates after tax, plus money not needed for goals. The plan for the scenario is built as if the path were certain (perfect foresight); the rows below it show what that costs if rates do something else.': 'Jeder Wert: Geld, das an deinen Zieldaten nach Steuern übrig bleibt (+) oder fehlt (−), plus Geld, das für keine Ziele gebraucht wird. Der Plan für das Szenario wird so gerechnet, als wäre der Zinspfad sicher (perfekte Voraussicht); die übrigen Zeilen zeigen, was das kostet, wenn sich die Zinsen anders entwickeln.',
 'Enter the change in basis points.': 'Gib die Änderung in Basispunkten ein.',
 'Enter the date from which the changed curve holds.': 'Gib das Datum ein, ab dem die geänderte Kurve gilt.',
 'Enter the date of this move.': 'Gib das Datum dieser Zinsänderung ein.',
 'Extra saving needed': 'Zusätzliche Sparrate nötig',
 'Fixed deposits follow by': 'Festgeld folgt mit',
 "For moves that aren't one number: e.g. short rates fall while long rates rise. Enter the change per maturity in bp; between maturities it is interpolated. It adds to the moves above.": 'Für Änderungen, die keine einzelne Zahl sind: z. B. fallen kurze Zinsen, während lange steigen. Gib die Änderung je Laufzeit in bp ein; dazwischen wird interpoliert. Sie kommt zu den Änderungen oben hinzu.',
 'How the strategy differs': 'So unterscheidet sich die Strategie',
 'How this is calculated': 'So wird gerechnet',
 'If rates follow …': 'Wenn die Zinsen …',
 "Compared with your current plan: %(g)s if the scenario happens, %(b)s if rates don't move as you assume.": 'Im Vergleich zu deinem aktuellen Plan: %(g)s, wenn das Szenario eintritt, %(b)s, wenn sich die Zinsen nicht wie angenommen bewegen.',
 'If you expect this path: what would change': 'Wenn du diesen Zinspfad erwartest: was sich ändern würde',
 'In the scenario': 'Im Szenario',
 'Interest rate risk': 'Zinsänderungsrisiko',
 'Market already prices': 'Markt preist schon ein',
 'Move': 'Änderung',
 'Moves add up: +25 bp in May and +25 bp in November means +50 bp from November on. 100 bp = 1 percentage point; negative values are cuts. ECB-style moves change short rates fully and long rates less (about a quarter at 5 years); “all maturities equally” shifts the whole curve.': 'Änderungen addieren sich: +25 bp im Mai und +25 bp im November ergeben +50 bp ab November. 100 bp = 1 Prozentpunkt; negative Werte sind Senkungen. EZB-Schritte ändern kurze Zinsen voll und lange weniger (bei 5 Jahren etwa ein Viertel); „Alle Laufzeiten gleich“ verschiebt die ganze Kurve.',
 'Moves are surprises on their date: rates jump then and stay until the next move. Every product keeps its spread over the government curve.': 'Änderungen kommen an ihrem Datum überraschend: Die Zinsen springen dann und bleiben bis zur nächsten Änderung. Jedes Produkt behält seinen Aufschlag auf die Bundeskurve.',
 'Moves come on top of your rate assumption': 'Die Änderungen kommen zu deiner Zinsannahme hinzu',
 "Moves of your scenario that are in the past no longer count: today's data already has the actual rates. Update the scenario.": 'Änderungen deines Szenarios, die in der Vergangenheit liegen, zählen nicht mehr: Die heutigen Daten enthalten schon die tatsächlichen Zinsen. Aktualisiere das Szenario.',
 'Not modelled: the tax base rate for the Vorabpauschale stays at 3.2 %%; no inflation; amounts on different dates are added without discounting.': 'Nicht modelliert: Der Basiszins für die Vorabpauschale bleibt bei 3,2 %%; keine Inflation; Beträge zu verschiedenen Daten werden ohne Abzinsung addiert.',
 'Nothing to buy today: the money waits for later purchases.': 'Heute nichts zu kaufen: Das Geld wartet auf spätere Käufe.',
 'Of which planned purchases': 'Davon geplante Käufe',
 'On top: <strong>your rate scenario</strong> (your assumption, not a forecast).': 'Zusätzlich: <strong>dein Zinsszenario</strong> (deine Annahme, keine Prognose).',
 'Overnight': 'Tagesgeldsatz',
 'Pass-through: fixed deposits and call money follow a move only partly (your settings above); Bunds, target-maturity and money-market ETFs fully. Retail rates never go below 0 %%.': 'Weitergabe: Festgeld und Tagesgeld folgen einer Zinsänderung nur teilweise (deine Einstellungen oben); Bundeswertpapiere, Laufzeit- und Geldmarkt-ETFs voll. Zinsen für Privatkunden fallen nie unter 0 %%.',
 'Pick a date after today: moves up to today are in the current data.': 'Wähle ein Datum nach heute: Änderungen bis heute sind in den aktuellen Daten enthalten.',
 'Plan for the scenario': 'Plan für das Szenario',
 'Plan today': 'Plan heute',
 'Rates as assumed (no scenario)': 'wie angenommen (ohne Szenario)',
 'Remove scenario': 'Szenario entfernen',
 'Revert to the plan without scenario': 'Zurück zum Plan ohne Szenario',
 "Same products, dates and amounts. What you bought or buy today keeps its rate; purchases planned for later, re-invested payouts and call money get the scenario's rates.": 'Gleiche Produkte, Daten und Beträge. Was du gekauft hast oder heute kaufst, behält seinen Zins; später geplante Käufe, wieder angelegte Auszahlungen und Tagesgeld bekommen die Zinsen des Szenarios.',
 'Save and calculate': 'Speichern und berechnen',
 'Scenario removed.': 'Szenario entfernt.',
 'See or revert': 'Ansehen oder zurücknehmen',
 'Shape': 'Form',
 'Share of a move that new fixed-deposit offers pass on. Bundesbank data 2022–25: about 0.7–0.9.': 'Anteil einer Zinsänderung, den neue Festgeldangebote weitergeben. Bundesbank-Daten 2022–25: etwa 0,7–0,9.',
 'Short by': 'Fehlbetrag',
 'Start from:': 'Starten mit:',
 'Target': 'Ziel',
 'The opposite scenario': 'sich umgekehrt entwickeln',
 "The plan for the scenario is the optimizer's result if the path were certain. It counts the re-investment of payouts at the assumed rates, so it can prefer “short now, lock in later” before hikes and long terms before cuts. The method is greedy and makes no optimality claim.": 'Der Plan für das Szenario ist das Ergebnis des Optimierers, als wäre der Zinspfad sicher. Er rechnet die Wiederanlage von Auszahlungen zu den angenommenen Zinsen mit, kann also vor Erhöhungen „jetzt kurz, später festlegen“ und vor Senkungen lange Laufzeiten bevorzugen. Das Verfahren ist gierig (greedy) und erhebt keinen Anspruch auf Optimalität.',
 'The rate path': 'Der Zinspfad',
 'There is no scenario to apply.': 'Es gibt kein Szenario, das du übernehmen kannst.',
 'This is a calculation from your assumption, not investment advice.': 'Das ist eine Berechnung aus deiner Annahme, keine Anlageberatung.',
 'Today, current plan': 'Heute, aktueller Plan',
 'Today, plan for the scenario': 'Heute, Plan für das Szenario',
 'Under this scenario the calculation selects a slightly different plan, but the difference is only %(g)s, below your €%(h)s hurdle for changes. Your plan holds up: no change needed.': 'In diesem Szenario wählt die Berechnung einen etwas anderen Plan, der Unterschied beträgt aber nur %(g)s, unter deiner Schwelle von €%(h)s für Änderungen. Dein Plan hält: keine Änderung nötig.',
 'Under this scenario the calculation selects the same plan as today. Your plan holds up: no change needed.': 'In diesem Szenario wählt die Berechnung denselben Plan wie heute. Dein Plan hält: keine Änderung nötig.',
 'Under your assumption the calculation selects a different plan: <strong>€%(g)s better</strong> if the scenario happens.': 'Unter deiner Annahme wählt die Berechnung einen anderen Plan: <strong>€%(g)s besser</strong>, wenn das Szenario eintritt.',
 'Use the plan for this scenario?': 'Den Plan für dieses Szenario übernehmen?',
 'Use the plan for this scenario…': 'Plan für dieses Szenario übernehmen …',
 'Values on the goal date after fees and tax. The optimizer funds goals with just enough money, so the plan for the scenario may show the same goal values but need less money (see “not needed for goals” below).': 'Werte am Zieldatum nach Gebühren und Steuern. Der Optimierer gibt jedem Ziel nur so viel Geld wie nötig; der Plan für das Szenario kann also gleiche Zielwerte zeigen, aber weniger Geld brauchen (siehe Geld, das für keine Ziele gebraucht wird, unten).',
 'What changes today': 'Was sich heute ändert',
 'What if the ECB moves rates? Describe a rate path, see how your current plan would do, and what the plan for that path would look like.': 'Was, wenn die EZB die Zinsen ändert? Beschreibe einen Zinspfad und sieh, wie dein aktueller Plan abschneiden würde und wie der Plan für diesen Pfad aussähe.',
 "What it costs if the path doesn't happen": 'Was es kostet, wenn der Zinspfad nicht eintritt',
 'Without scenario': 'Ohne Szenario',
 'Yes, use this plan': 'Ja, diesen Plan übernehmen',
 'Your current plan in this scenario': 'Dein aktueller Plan in diesem Szenario',
 'Your current plan is revalued with the same products, dates and amounts; investments you hold or buy today keep their terms and are held to maturity (no price risk on the goal date).': 'Dein aktueller Plan wird mit denselben Produkten, Daten und Beträgen neu bewertet; Anlagen, die du hältst oder heute kaufst, behalten ihre Konditionen und werden bis zur Fälligkeit gehalten (kein Kursrisiko am Zieldatum).',
 'Your investment plan follows this scenario.': 'Dein Anlageplan folgt diesem Szenario.',
 'Your investment plan, cash flows and “This month” will then assume your rate scenario. You can revert at any time.': 'Dein Anlageplan, die Cash Flows und „Dieser Monat“ gehen dann von deinem Zinsszenario aus. Du kannst das jederzeit zurücknehmen.',
 'Your plan already follows this scenario.': 'Dein Plan folgt bereits diesem Szenario.',
 'Your plan assumes rates stay as today, so your moves are the whole change.': 'Dein Plan nimmt an, dass die Zinsen bleiben wie heute; deine Änderungen sind also die ganze Veränderung.',
 'Your plan follows <strong>your rate scenario</strong> (your assumption, not a forecast).': 'Dein Plan folgt <strong>deinem Zinsszenario</strong> (deine Annahme, keine Prognose).',
 'Your plan no longer follows a rate scenario.': 'Dein Plan folgt keinem Zinsszenario mehr.',
 'Your plan uses these forward rates, so your moves are surprises on top of them.': 'Dein Plan nutzt diese Terminzinsen; deine Änderungen sind also Überraschungen zusätzlich dazu.',
 'Your rate scenario': 'Dein Zinsszenario',
 'Your scenario': 'deinem Szenario folgen',
 'call money %(a)s · re-investments %(b)s (before tax)': 'Tagesgeld %(a)s · Wiederanlagen %(b)s (vor Steuern)',
 'curve change': 'Kurvenänderung',
 'for': 'für',
 'for all goals and planned payments': 'für alle Ziele und geplanten Zahlungen',
 'interest over 12 months': 'Zinsen über 12 Monate',
 'or €%(x)s/month more': 'oder €%(x)s/Monat mehr',
 'per month, to keep every goal on track': 'pro Monat, damit jedes Ziel auf Kurs bleibt',
 'planned payment, floating interest at 0 %%': 'geplante Zahlung, variable Zinsen mit 0 %%',
 "rates implied by today's market": 'vom heutigen Markt implizierte Zinsen',
 'rates stay as today': 'Zinsen bleiben wie heute',
 'until %(d)s': 'bis %(d)s',
 'year': 'Jahr',
 'years': 'Jahre',
 "“Market already prices”: how much today's curve already expects the 3-month rate to have moved by that date (forward rate minus today's rate; includes a term premium).": '„Markt preist schon ein“: um wie viel sich der 3-Monats-Zins laut heutiger Kurve bis zu diesem Datum schon verändert haben sollte (Terminzins minus heutiger Zins; enthält eine Laufzeitprämie).',
 'ECB raises 4 × 25 bp': 'EZB erhöht 4 × 25 bp',
 'ECB cuts 4 × 25 bp': 'EZB senkt 4 × 25 bp',
 '+1 pp shock in 6 months': '+1 Pp.-Schock in 6 Monaten',
 '−1 pp shock in 6 months': '−1 Pp.-Schock in 6 Monaten',
 'You changed the scenario, so your plan no longer follows it. Apply it again if you want to.': 'Du hast das Szenario geändert, daher folgt dein Plan ihm nicht mehr. Übernimm es erneut, wenn du möchtest.',
 'Your plan now follows your rate scenario. This is not a forecast; you can revert at any time on “Interest rate risk”.': 'Dein Plan folgt jetzt deinem Zinsszenario. Das ist keine Prognose; du kannst es jederzeit unter „Zinsänderungsrisiko“ zurücknehmen.',
 '%(n)s purchases': '%(n)s Käufe',
 'A plan built for this path does €%(g)s better if the path happens.': 'Ein Plan für diesen Zinspfad schneidet €%(g)s besser ab, wenn der Pfad eintritt.',
 'A plan built for this path would differ by only %(g)s, below your €%(h)s threshold for changes.': 'Ein Plan für diesen Zinspfad würde nur um %(g)s abweichen, unter deiner Schwelle von €%(h)s für Änderungen.',
 'Add a move': 'Zinsänderung hinzufügen',
 'And later': 'Und später',
 'Change assumption': 'Annahme ändern',
 'Change of short-term rates against today, in basis points (100 bp = 1 percentage point).': 'Veränderung der kurzfristigen Zinsen gegenüber heute, in Basispunkten (100 bp = 1 Prozentpunkt).',
 'Changed, not calculated yet': 'Geändert, noch nicht berechnet',
 'Click into the chart to add a move, drag a point to change date and size, double-click or press Delete to remove it.': 'Klicke ins Diagramm, um eine Zinsänderung hinzuzufügen, ziehe einen Punkt, um Datum und Größe zu ändern, Doppelklick oder Entf entfernt ihn.',
 'Examples': 'Beispiele',
 'Expected': 'Erwartet',
 'Extra saving to stay on track': 'Zusätzliche Sparrate, um auf Kurs zu bleiben',
 'Forward rates (your plan without moves)': 'Terminzinsen (dein Plan ohne Änderungen)',
 'How far banks pass moves on': 'Wie stark Banken Zinsänderungen weitergeben',
 'If you expect this path: how your plan would change': 'Wenn du diesen Zinspfad erwartest: so würde sich dein Plan ändern',
 'Market': 'Markt',
 'Market expectation for the ECB deposit rate': 'Markterwartung für den EZB-Einlagensatz',
 'Market expectations (ECB Watch)': 'Markterwartungen (ECB Watch)',
 'Market expectations are not available right now.': 'Markterwartungen sind gerade nicht verfügbar.',
 'Market expectations: ECB Watch (ecb-watch.eu) derives probabilities for the ECB deposit rate from €STR futures. It has no published licence; we fetch it at most every 6 hours and keep a local copy.': 'Markterwartungen: ECB Watch (ecb-watch.eu) leitet Wahrscheinlichkeiten für den EZB-Einlagensatz aus €STR-Futures ab. Eine Lizenz ist nicht veröffentlicht; wir rufen die Daten höchstens alle 6 Stunden ab und speichern eine lokale Kopie.',
 'Meeting': 'Sitzung',
 'Moves add up. ECB-style moves change short rates fully and long rates less (about a quarter at 5 years); “all maturities equally” shifts the whole curve.': 'Änderungen addieren sich. EZB-Schritte ändern kurze Zinsen voll und lange weniger (bei 5 Jahren etwa ein Viertel); „Alle Laufzeiten gleich“ verschiebt die ganze Kurve.',
 'Moves come on top of the forward rates your plan uses.': 'Die Änderungen kommen zu den Terminzinsen hinzu, die dein Plan nutzt.',
 "Moves come on top of your plan's assumption that rates stay as today.": 'Die Änderungen kommen zur Annahme deines Plans hinzu, dass die Zinsen bleiben wie heute.',
 'No change needed.': 'Keine Änderung nötig.',
 'Nothing to buy today in either plan: the differences start later.': 'In keinem der beiden Pläne wird heute etwas gekauft: Die Unterschiede beginnen später.',
 'On this path': 'Auf diesem Pfad',
 'On this path the calculation picks the same plan as today.': 'Auf diesem Pfad wählt die Berechnung denselben Plan wie heute.',
 'Plan for the path': 'Plan für den Pfad',
 'Plan for the path minus current plan, after tax, if rates follow …': 'Plan für den Pfad minus aktueller Plan, nach Steuern, wenn die Zinsen …',
 'Probabilities of the ECB deposit facility rate (today %(r)s %%) after each meeting, derived from €STR futures by <a href="https://ecb-watch.eu" rel="noopener" target="_blank">ECB Watch</a>, a private project for educational use.': 'Wahrscheinlichkeiten für den EZB-Einlagensatz (heute %(r)s %%) nach jeder Sitzung, aus €STR-Futures abgeleitet von <a href="https://ecb-watch.eu" rel="noopener" target="_blank">ECB Watch</a>, einem privaten Projekt für Bildungszwecke.',
 'Remove': 'Entfernen',
 "Same products, dates and amounts. What you bought or buy today keeps its rate; later purchases, re-invested payouts and call money get the path's rates.": 'Gleiche Produkte, Daten und Beträge. Was du gekauft hast oder heute kaufst, behält seinen Zins; spätere Käufe, wieder angelegte Auszahlungen und Tagesgeld bekommen die Zinsen des Pfads.',
 'The plan for the path is built as if the path were certain; the other columns show what that costs if rates do something else.': 'Der Plan für den Pfad wird gerechnet, als wäre der Pfad sicher; die anderen Spalten zeigen, was das kostet, wenn sich die Zinsen anders entwickeln.',
 'This month and Cash flows use it too.': '„Dieser Monat“ und die Cash Flows nutzen es auch.',
 'Total by then': 'Gesamt bis dahin',
 'Under your assumption the calculation picks different products. Here is what changes:': 'Unter deiner Annahme wählt die Berechnung andere Produkte. Das ändert sich:',
 'Use the plan for this path?': 'Den Plan für diesen Pfad übernehmen?',
 'Use the plan for this path…': 'Plan für diesen Pfad übernehmen …',
 'What if the ECB moves rates? Draw a rate path and see what it does to your plan.': 'Was, wenn die EZB die Zinsen ändert? Zeichne einen Zinspfad und sieh, was er mit deinem Plan macht.',
 "What you'd do differently today": 'Was du heute anders machen würdest',
 "You'll see what changes today before anything is switched.": 'Du siehst zuerst, was sich heute ändert, bevor etwas umgestellt wird.',
 'Your current plan on this path': 'Dein aktueller Plan auf diesem Pfad',
 'Your investment plan, cash flows and “This month” will then assume your rate path. You can revert at any time.': 'Dein Anlageplan, die Cash Flows und „Dieser Monat“ gehen dann von deinem Zinspfad aus. Du kannst das jederzeit zurücknehmen.',
 'Your path': 'Dein Pfad',
 'Your plan already follows this path.': 'Dein Plan folgt bereits diesem Pfad.',
 "Your plan already uses forward rates from the yield curve, which contain the market's expectations. “Market expectation” therefore adds only the difference between ECB Watch and those forwards.": 'Dein Plan nutzt bereits Terminzinsen aus der Zinskurve, die die Markterwartungen enthalten. „Markterwartung“ fügt daher nur den Unterschied zwischen ECB Watch und diesen Terminzinsen hinzu.',
 'Your plan today': 'Dein Plan heute',
 'Your rate path': 'Dein Zinspfad',
 'as of %(d)s': 'Stand %(d)s',
 'changed': 'geändert',
 'changes': 'ändert sich',
 'comes in': 'kommt dazu',
 'dot: expected, line: 10–90 %% range': 'Punkt: erwartet, Linie: 10–90-%%-Spanne',
 'drops out': 'fällt weg',
 'fixed deposits %(a)s, call money %(b)s': 'Festgeld %(a)s, Tagesgeld %(b)s',
 'for goals that would fall short': 'für Ziele, die sonst zu kurz kämen',
 'from %(a)s → %(b)s': 'ab %(a)s → %(b)s',
 'in': 'dazu',
 'later purchases %(a)s · call money %(b)s': 'spätere Käufe %(a)s · Tagesgeld %(b)s',
 'market': 'Markt',
 'no change': 'keine Änderung',
 'out': 'weg',
 'planned for later (hatched)': 'für später geplant (schraffiert)',
 'planned payment · %(d)s': 'geplante Zahlung · %(d)s',
 'starts today': 'beginnt heute',
 'stays': 'bleibt',
 'stored copy': 'gespeicherte Kopie',
 'you': 'du',
 '“Market expectation” uses the probability-weighted rate per meeting, “Most likely ECB decisions” the most likely rate.': '„Markterwartung“ nutzt den wahrscheinlichkeitsgewichteten Zins je Sitzung, „Wahrscheinlichste EZB-Entscheidungen“ den wahrscheinlichsten Zins.',
 '€%(x)s by %(d)s': '€%(x)s bis %(d)s',
 'Market expectation': 'Markterwartung',
 'Most likely ECB decisions': 'Wahrscheinlichste EZB-Entscheidungen',
 'ECB-style': 'EZB-Stil',
 'Parallel (all maturities)': 'Parallel (alle Laufzeiten)',
 'Moves add up. ECB-style moves change short rates fully and long rates less (about a quarter at 5 years); “parallel” shifts the whole curve.': 'Änderungen addieren sich. EZB-Schritte ändern kurze Zinsen voll und lange weniger (bei 5 Jahren etwa ein Viertel); „parallel“ verschiebt die ganze Kurve.',
 '(opens in a new window)': '(öffnet in einem neuen Fenster)',
 'Market expectations are not built in: the ECB Watch button opens ecb-watch.eu (a private project that derives probabilities for ECB decisions from €STR futures) so you can compare them with your own moves.': 'Markterwartungen sind nicht eingebaut: Der Button „ECB Watch“ öffnet ecb-watch.eu (ein privates Projekt, das Wahrscheinlichkeiten für EZB-Entscheidungen aus €STR-Futures ableitet), damit du sie mit deinen eigenen Änderungen vergleichen kannst.',
 'Probabilities for the next ECB decisions, from €STR futures. Enter the moves you find plausible here.': 'Wahrscheinlichkeiten für die nächsten EZB-Entscheidungen, aus €STR-Futures. Trage hier die Änderungen ein, die du für plausibel hältst.',
 'What markets expect (ECB Watch)': 'Was der Markt erwartet (ECB Watch)',
 'Your assumption (edited yield curve)': 'Deine Annahme (bearbeitete Zinskurve)',
 'Track goals': 'Ziele verfolgen',
 'Saving takes the amount from your cash balance. You can undo it on “Track goals”.': 'Beim Speichern wird der Betrag von deinem Guthaben abgezogen. Unter „Ziele verfolgen“ kannst du es rückgängig machen.',
 'Track goals and Cash flows use it too.': '„Ziele verfolgen“ und die Cash Flows nutzen es auch.',
 'Your investment plan, cash flows and “Track goals” will then assume your rate path. You can revert at any time.': 'Dein Anlageplan, die Cash Flows und „Ziele verfolgen“ gehen dann von deinem Zinspfad aus. Du kannst das jederzeit zurücknehmen.',
 'Recorded under Track goals': 'Unter „Ziele verfolgen“ erfasst',
 'Investments made: %(n)s': 'Anlagen getätigt: %(n)s',
 'made': 'erledigt',

 # --- Landing page (templates/core/home.html): fill in the German text. Empty '' = English is shown. ---
 # Already translated above and reused here: 'How it works', 'For banks', 'Get started'.
 "Save for what's next": 'Spare für deine Zukunft',
 'Turn life goals into a bond ladder.': 'Mach aus deinen Träumen eine Zinstreppe.',
 "Tell us what you're saving for and when. Zinstreppe spreads your money across insured fixed deposits, German government bonds and target-maturity ETFs, so each goal is funded right on time.": 'Erzähl uns, für was du sparst. Zugeschnitten auf deine Befürdnisse, optimiert Zinstreppe deine Anlagestrategie in Festzinsprodukten, Staatsanleihen und Target-Maturity ETFs. So erreichst du jedes Ziel, ohne dir Sorgen machen zu müssen.',
 'Go to my goals': 'Meine Ziele',
 'Plan my first goal': 'Plane mein erstes Ziel',
 'Example ladder': 'Ein Beispiel',
 "Master's degree · Sept 2028": 'Masterabschluss · Sept 2028',
 '€8,000': '€8.000',
 'One plan, three building blocks': 'Ein Plan, drei Bausteine',
 'Safe instruments, matched to your dates.': 'Sichere Instrumente, passend für deine Ziele',
 'Fixed deposits': 'Festzinsprodukte',
 'Deposit-insured up to €100k per bank. Locked rate, known maturity.': 'Einlagensicherung bis zu €100k pro Bank. Fester Zins, feste Laufzeit.',
 'German Bunds': 'Bundesanleihen',
 'Government bonds held to maturity, with no bank risk on the principal.': 'Staatsanleihen bis zum Laufzeitende, kalkuliertes Kreditrisiko.',
 'Target-maturity ETFs': 'Laufzeit-ETFs',
 'Diversified bond baskets that mature in a set year, from small amounts.': 'Diversifizierte Anleiheportfolios, die perfekt auf deine Ziele passen, schon ab kleinen Summen.',
 'From goal to cash-flow calendar in three steps.': 'Vom Ziel bis zur Investment-Strategie in drei Schritten.',
 'State your goals': 'Erzähl uns deine Ziele',
 "€8k for my Master's in Sept 2028, give or take six months.": '€8k für meinen Master in Sep 2028, plus-minus sechs Monate.',
 'Get your ladder': 'Erstelle dein Portfolio',
 'Each goal gets its own rungs, maturing just before you need the money.': 'Jedes Ziel bekommt sein eigenes Portfolio, dass sich gerade rechtzeitig auszahlt, wenn du das Geld brauchst.',
 'Stay on track': 'Bleib up-to-date',
 'When rates move or a promo ends, you get a re-optimisation proposal.': 'Wenn sich Zinsen ändern, erstellt dir Zinstreppe ein neues optimiertes Portfolio.',
 'Reach savers when they plan.': 'Erreichen Sie SparerInnen, wenn sie investieren.',
 "Place your fixed-income offers in clearly labelled slots next to users' ladders. Pay per click or a flat weekly fee.": 'Platzieren Sie Ihre Festzinsprodukte auf Zinstreppe. Im pro Klick Modell oder als wöchentliche Flatrate.',
 'Self-service portal for offers and campaigns': 'Portal für Angebote und Kampagnen',
 'Transparent impressions, clicks and spend': 'Transparente Userdaten',
 'Every campaign reviewed before it goes live': 'Jede Kampagne wird reviewed, bevor sie live geht',
 'Ads never change the calculated ladder': 'Werbung verändert nie das Portfolio',
 'Open advertiser portal': 'Werbeportal öffnen',
 'Your first goal takes two minutes.': 'Dein erstes Ziel braucht nur zwei Minuten.',

 'Ads never influence your ladder.': 'Werbung beeinflusst nie dein Portfolio.',
 'Broker conditions (fees, interest on cash) are sample values from comparison sites, not verified against the price lists.': 'Broker Konditionen (Gebühren, Zinsen) sind Beispielwerte von Vergleichsanbietern, nicht verifiziert gegen tatsächliche Preislisten.',
 'PLEASE READ FIRST': 'WICHTIGER HINWEIS',
 'Comparison and analysis, not advice': 'Vergleich und Analyse, keine Beratung',
 'Zinstreppe compares products and analyses your plan. This is not investment advice and not tax advice. Rates and tax figures are estimates based on your inputs and may be wrong or out of date.': 'Zinstreppe vergleicht Produkte und analysiert deinen Plan. Das ist keine Anlageberatung und keine steuerliche Beratung. Zinsen und Steuern sind Schätzungen, die auf den Benutzereingaben basieren. Diese Daten können falsch oder veraltet sein.',
'If in doubt, talk to a certified financial adviser or tax adviser before you act.': 'Wenn Sie sich unsicher sind, konsultieren Sie zertifizierte AnlageberaterInnen oder SteuerberaterInnen, bevor Sie investieren.',
'I understand': 'Ich verstehe',

 # --- templates/planner/_disclaimer.html: fill in the German text. Empty '' = English is shown. ---
 # The two German texts below are copied from your entries 'PLEASE READ FIRST' and the paragraph without <strong> above
 # (the template uses these exact keys; capitals come from CSS). Those two older entries are now unused.
 'Please read first': 'Wichtiger Hinweis',
 'Zinstreppe compares products and analyses your plan. This is <strong>not investment advice and not tax advice</strong>. Rates and tax figures are estimates based on your inputs and may be wrong or out of date.': 'Zinstreppe vergleicht Produkte und analysiert deinen Plan. Das ist <strong>keine Anlageberatung und keine steuerliche Beratung</strong>. Zinsen und Steuern sind Schätzungen, die auf den Benutzereingaben basieren. Diese Daten können falsch oder veraltet sein.',
 'Not investment advice and not tax advice.': 'Keine Anlageberatung und keine Steuerberatung.',
 'Zinstreppe compares products and analyses your plan. Rates and tax figures are estimates based on your inputs and may be wrong or out of date. If in doubt, talk to a certified financial adviser or tax adviser before you act.': 'Zinstreppe vergleicht Produkte und analysiert deinen Plan. Zinsen und Steuern sind Schätzungen, die auf deinen EIngaben basieren. Sie können falsch oder veraltet sein. Wenn du dir unsicher bist, rede mit einer zertifizierten Finanz- oder Steuerberaterin, bevor du handelst.',

 # --- templates/planner/_tax_panel.html: fill in the German text. Empty '' = English is shown. ---
 'Close the tax details': 'Steuerdetails schließen',
 "Your saver's allowance, year by year": 'Dein jährlicher Steuerfreibetrag',
 "You told us your income is below the basic allowance, so the interest is calculated tax-free. Ask your tax office for a non-assessment certificate (NV-Bescheinigung) so banks don't withhold tax.": 'Dein Einkommen ist unter dem Freibetrag, deine Zinseinnahmen sind also steuerfrei. Frage deine Steuerberaterin nach eine "NV-Bescheinigung" damit Banken Steuern nicht vorsorglich einbehalten.',
 'Calculated at your estimated personal rate of %(rate_pct)s %% (Günstigerprüfung in the tax return).': 'Berechnet mit deinem geschätzten persönlichen Steuersatz von %(rate_pct)s %% (Günstigerprüfung).',
 'Interest above the allowance is taxed at %(rate_pct)s %% (25 %% flat tax + solidarity surcharge + %(church)s %% church tax).': 'Zinseinnahmen über den Freibetrag hinaus werden mit %(rate_pct)s %% versteuert (25 %% Basissatz + Solidaritätszuschlag + %(church)s %% Kirchensteuer).',
 'Interest above the allowance is taxed at %(rate_pct)s %% (25 %% flat tax + solidarity surcharge).': 'Zinseinnahmen über den Freibetrag hinaus werden mit %(rate_pct)s %% versteuert (25 %% Basissatz + Solidaritätszuschlag)',
 'Allowance for this plan: €%(x)s per year.': 'Freibetrag für diesen Plan: €%(x)s pro Jahr.',
 'Year': 'Jahr',
 'Interest & gains': 'Zinsen und Erträge',
 'Allowance used': 'Genutzter Freibetrag',
 'Tax': 'Steuern',
 '€%(a)s of €%(b)s': '€%(a)s von €%(b)s',
 'Suggested exemption orders (Freistellungsaufträge) for %(fsa_year)s': 'Empfohlene Freistellungsaufträge für %(fsa_year)s',
 'Only banks and brokers that deduct German tax automatically accept an exemption order. With a tax return, a different split is corrected anyway. The split mainly saves you paperwork and cash flow.': 'Freistellungsaufträge werden nur von Banken und Brokern berücksichtigt, die deutsche Steuern automatisch einbehalten. Mit steuerlich relevanten Erträgen werden ohnehin unterschiedliche Splits relevant. Der Split erspart dir vor allem Bürokratie und unnötige Cash Flows.',
 'Bank / broker': 'Bank / Broker',
 'Expected income': 'Erwartetes Einkommen',
 'Suggested order': 'Empfohlene Freistellung',
 'Set now': 'Jetzt freigestellt',
 'For your tax return (Anlage KAP)': 'Für deine Steuererklärung (Anlage KAP)',
 "These banks don't deduct German tax, so their interest must be declared in your tax return. The allowance is applied there.": 'Diese Banken behalten deutsche Steuern nicht automatisch ein, deine Zinserträge müssen also auf deiner Steuererklärung ausgewiesen werden. Der Freibetrag wird dann dort angewandt.',
 "<strong>Vorabpauschale:</strong> accumulating funds are taxed a little each January (advance lump sum). Keep a few euros in your broker's clearing account then. The dates are in the cash-flow calendar (Cash flows tab).": '<strong>Vorabpauschale:</strong> Anlagen werden mit der Vorabpauschale jeden Januar gering besteuert. Hierfür brauchst du jeden Januar ein paar Euro als Guthaben bei deinen Banken und Brokern. Wann genau ist in deinem Cash-Flow Kalender dargestellt.',
 'Low income (below about €12,348 a year in 2026)? Then your interest may be tax-free: choose "income below the basic allowance" in the settings and ask your tax office for an NV certificate.': 'Niedriges Einkommen (< €12.348 in 2026)? Dann könnten deine Zinserträge steuerfrei sein: wähle. "Einkommen unter Freibetrag" in den Einstellungen aus und frage deine Steuerberaterin nach einer NV-Bescheinigung.',
 'Estimates only, not tax advice. Simplifications: losses offset gains in the same year; the 2026 Basiszins (3.20 %%) is assumed for later years.': 'Dies sind nur Schätzungen, keine Steuerberatung. Angewandte Vereinfachung: Verluste gleichen Erträge im gesamten Jahr aus; Der Basiszins für 2026 (3.20 %%) wird hier auch für spätere Jahre angenommen.',

 # --- templates/planner/how_we_rank.html: fill in the German text. Empty '' = English is shown. ---
 'Transparency': 'Transparenz',
 'Zinstreppe compares products and analyses your plan. It is not investment advice and not tax advice.': 'Zinstreppe vergleicht Produkte und analysiert deinen Plan. Das ist keine Anlageberatung und keine Steuerberatung.',
 'In short': 'Zusammengefasst:',
 'For every goal, each eligible product is valued on the goal date <strong>after fees and tax</strong>; the highest value wins. A new account only if it beats your existing ones by your hurdle.': 'Für jedes Ziel bewerten wir gemäß deinem Anlageuniversum geeignete Produkte für das Zieldatum <strong>nach Gebühren und Steuern</strong>; das höchst bewertete produkt gewinnt. Ein neuer Account wird nur inkludiert, wenn das hierdurch ermöglichte Investment deine eingestellte Account-Hürde übersteigt.',
 "Only deposit-insured banks, German Bunds and bond ETFs, within <strong>your investment universe</strong> and your goal's liquidity.": 'Wir verwenden nur Banken mit Einlagensicherung, Staatsanleihen und Anleihe ETFs aus deinem <strong>Anlageuniversum</strong>, die zu deiner Liquidität passen.',
 "Future rates follow <strong>your rate assumption</strong>: rates stay as today, or rates implied by today's market (forward rates). Neither is a forecast.": 'Zukünftige Zinsschätzungen folgen deinen <strong>Zinsannahmen</strong>: Zukünftige Zinsen bleiben wie heute oder zukünftige Zinsen entstehen duch Markterwartungen (Implied Forward Rates). Beides ist keine Prognose, sondern eine Annahme.',
 '<strong>Ads and affiliate links never change the ranking</strong>; they are added afterwards and labelled.': '<strong>Werbung und Affiliate-Links beeinflussen nie unser Rating.</strong>; sie werden nachträglich hinzugefügt und gekennzeichnet.',
 'Open a section below for the details and sources.': 'Öffne einen der folgenden Abschnitte, um mehr zu erfahren:',
 'Rates for future investments: two assumptions': 'Zinsen für zukünftige Investments: zwei Annahmen',
 "Money invested today uses today's offers. Money invested later (monthly savings, maturities, call money over time) needs an assumption about future rates. You choose it in your investment universe. Neither is a <strong>forecast</strong>.": 'Heute investiertes Geld verwendet heutige Konditionen. Zukünftig investiertes Geld (monatliche Sparraten, Rückzahlungen oder Tagesgeld) basiert auf Annahmen über die Entwicklung zukünftiger Zinsen. Diese Annahmen stellst du in deinem Anlageuniversum ein. Wir stellen keine <strong>Prognose</strong> über Zinsentwicklungen bereit.',
 "<strong>Rates stay as today</strong> (default). Each maturity keeps today's yield: call money keeps its rate; a deposit opened later pays today's rate for its term; a Bund or ETF bought later is priced at today's yield moved along the curve, so it ages like today's shorter bonds (roll-down). This is the random-walk benchmark for yields, a tough one to beat at short horizons (Diebold &amp; Li 2006 beat it only at 6–12-month horizons).": '<strong>Zinsen bleiben wie heute</strong> (Standard). Jede Laufzeit behält ihre heutige Rendite: Tagesgeld behält seinen Zins; Festgeld, das später angelegt wird, bringt den heutigen Zins für seine Laufzeit; eine später gekaufte Bundesanleihe oder ein später gekaufter ETF wird zur heutigen Rendite entlang der Kurve bewertet, altert also wie heutige kürzere Anleihen (Roll-down). Das ist der Random-Walk-Vergleichsmaßstab für Renditen, der auf kurze Sicht schwer zu schlagen ist (Diebold &amp; Li 2006 schlagen ihn nur bei Horizonten von 6–12 Monaten).',
 '<strong>Rates implied by today\'s market</strong> (forward rates). A rate fixed at a later date s for t years is the forward rate f(s, s+t), defined by z(s+t)·(s+t) = z(s)·s + f(s, s+t)·t on continuously compounded zero rates z. Under the pure expectations hypothesis forwards equal expected future rates; empirically they also contain a term premium that varies over time (Fama &amp; Bliss 1987; Campbell &amp; Shiller 1991; Cochrane &amp; Piazzesi 2005), so they tend to overstate future rates when the curve rises. With forwards, "invest for 2 years now" and "invest for 1 year, then again for 1 year" are worth the same before product spreads, fees and tax (no-arbitrage); only a Bund holder can actually lock these rates in, a saver can\'t.': '<strong>Vom heutigen Markt implizierte Zinsen</strong> (Terminzinsen). Ein Zins, der zu einem späteren Zeitpunkt s für t Jahre festgelegt wird, ist der Terminzins f(s, s+t), definiert durch z(s+t)·(s+t) = z(s)·s + f(s, s+t)·t mit stetig verzinsten Nullkuponzinsen z. Nach der reinen Erwartungshypothese entsprechen Terminzinsen den erwarteten künftigen Zinsen; empirisch enthalten sie zusätzlich eine zeitlich schwankende Laufzeitprämie (Fama &amp; Bliss 1987; Campbell &amp; Shiller 1991; Cochrane &amp; Piazzesi 2005) und überschätzen künftige Zinsen daher tendenziell, wenn die Kurve steigt. Mit Terminzinsen sind „jetzt für 2 Jahre anlegen“ und „für 1 Jahr anlegen, dann noch einmal für 1 Jahr“ vor Produktaufschlägen, Gebühren und Steuern gleich viel wert (Arbitragefreiheit); nur wer Bundesanleihen hält, kann diese Zinsen tatsächlich festschreiben, ein Sparer kann das nicht.',
 "<strong>Every product keeps its spread.</strong> Its rate later = its rate today + [the rate assumed on the curve for its term at that date] − [today's rate on the official curve for that term]:": '<strong>Jedes Produkt behält seinen Aufschlag.</strong> Sein späterer Zins = sein heutiger Zins + [der zu diesem Zeitpunkt auf der Kurve angenommene Zins für seine Laufzeit] − [der heutige Zins auf der offiziellen Kurve für diese Laufzeit]:',
 "Fixed deposits: today's rate for the term plus the curve change for that term. This assumes a bank's spread over Bunds stays the same; in reality deposit rates follow market rates only partly (Drechsler, Savov &amp; Schnabl 2017).": 'Festgeld: der heutige Zins für die Laufzeit plus die Veränderung der Kurve für diese Laufzeit. Das setzt voraus, dass der Aufschlag einer Bank gegenüber Bundesanleihen gleich bleibt; in Wirklichkeit folgen Einlagenzinsen den Marktzinsen nur teilweise (Drechsler, Savov &amp; Schnabl 2017).',
 'Call money, parked payouts and money-market ETFs: today\'s rate plus the change of the 1-month forward rate over time. These products earn the overnight rate €STR, so their forward path comes from the <strong>€STR swap (OIS) curve</strong>, the market\'s price for future €STR, rather than from the Bund curve, which also prices Bund-specific effects. We use public indicative quotes as <strong>sample values</strong> (dated in the data section), not licensed market data; without them the Bund curve is used. Under "rates stay as today" the floating rates stay where they are. <strong>Top call-money rates are temporary</strong>: a bonus rate counts until it ends (the date in the data, else its months counted from today); a bonus for new customers only counts for an account you do not have yet. Then the base rate applies, but never more than the typical call-money rate, the median of all offers in our data. Without a bonus, the offer\'s rate holds for 6 months before that cap applies. Payouts parked in an account you already have earn the typical rate from the start. Retail deposit and call-money rates are floored at 0 %%; money-market ETFs are not. Banks pass €STR changes on only partly and with a delay (Drechsler, Savov &amp; Schnabl 2017), which matters more than the choice of curve.': 'Tagesgeld, geparkte Auszahlungen und Geldmarkt-ETFs: der heutige Zins plus die Veränderung des 1-Monats-Terminzinses im Zeitverlauf. Diese Produkte verdienen den Tagesgeldsatz €STR, daher stammt ihr Terminpfad aus der <strong>€STR-Swapkurve (OIS)</strong>, dem Marktpreis für den künftigen €STR, statt aus der Bundkurve, in die auch Bund-spezifische Effekte einfließen. Wir verwenden öffentliche indikative Kurse als <strong>Beispielwerte</strong> (mit Datum im Datenabschnitt), keine lizenzierten Marktdaten; ohne sie wird die Bundkurve verwendet. Unter „Zinsen bleiben wie heute“ bleiben die variablen Zinsen, wo sie sind. <strong>Top-Tagesgeldzinsen sind befristet</strong>: Ein Aktionszins zählt bis zu seinem Ende (dem Datum in den Daten, sonst seine Monate ab heute); eine Neukundenaktion zählt nur für ein Konto, das du noch nicht hast. Danach gilt der Basiszins, aber nie mehr als der typische Tagesgeldzins, der Median aller Angebote in unseren Daten. Ohne Aktion gilt der Zins eines Angebots 6 Monate, bevor diese Obergrenze greift. Auszahlungen, die auf einem Konto geparkt werden, das du schon hast, verdienen von Anfang an den typischen Zins. Einlagen- und Tagesgeldzinsen für Privatkunden sind nach unten bei 0 %% begrenzt, Geldmarkt-ETFs nicht. Banken geben €STR-Änderungen nur teilweise und verzögert weiter (Drechsler, Savov &amp; Schnabl 2017); das ist wichtiger als die Wahl der Kurve.',
 "Bunds (forward mode): the no-arbitrage forward price of today's quote (cost of carry: today's price minus the present value of coupons until the purchase, grown at the curve plus the bond's own spread), converted to a yield at the purchase's settlement date.": 'Bundesanleihen (Terminmodus): der arbitragefreie Terminpreis des heutigen Kurses (Cost of Carry: heutiger Preis minus Barwert der Kupons bis zum Kauf, aufgezinst mit der Kurve plus dem eigenen Aufschlag der Anleihe), umgerechnet in eine Rendite zum Valutatag des Kaufs.',
 "Target-maturity ETFs: today's fund yield shifted at the average maturity of its bonds (an approximation for a portfolio).": 'Laufzeit-ETFs: die heutige Fondsrendite, verschoben bei der durchschnittlichen Restlaufzeit seiner Anleihen (eine Näherung für ein Portfolio).',
 'Planned payments are still funded on a guarantee basis: floating interest counts at 0 %%.': 'Geplante Zahlungen werden weiterhin auf Garantiebasis finanziert: Variable Zinsen zählen mit 0 %%.',
 "<strong>The curve.</strong> The official curve is the Bundesbank's yields on listed Federal securities with annual coupons (1–10 years; values derived from the Bundesbank's own term-structure estimate), plus €STR as the overnight rate. We bootstrap zero rates and fit a Nelson-Siegel curve (Nelson &amp; Siegel 1987) with the decay fixed as in Diebold &amp; Li (2006), by least squares with extra weight on €STR. The fit is smooth, so it misses single points by a few basis points (shown next to the curve). You can edit the curve or shift it; your edits change future rates only, while today's offers and today's spreads stay measured against the official curve. €STR is an unsecured interbank rate and Bunds are sovereign: we accept that small difference.": '<strong>Die Kurve.</strong> Die offizielle Kurve sind die Renditen börsennotierter Bundeswertpapiere mit jährlichen Kupons der Bundesbank (1–10 Jahre; Werte aus der eigenen Zinsstrukturschätzung der Bundesbank), plus €STR als Tagesgeldsatz. Wir bootstrappen Nullkuponzinsen und passen eine Nelson-Siegel-Kurve an (Nelson &amp; Siegel 1987), mit fest vorgegebenem Abklingparameter wie bei Diebold &amp; Li (2006), per Kleinste-Quadrate-Schätzung mit zusätzlichem Gewicht auf €STR. Die Anpassung ist glatt und verfehlt einzelne Punkte daher um einige Basispunkte (neben der Kurve angezeigt). Du kannst die Kurve bearbeiten oder verschieben; deine Änderungen wirken nur auf künftige Zinsen, die heutigen Angebote und heutigen Aufschläge werden weiter an der offiziellen Kurve gemessen. €STR ist ein unbesicherter Interbankenzins, Bundesanleihen sind Staatsanleihen: Diesen kleinen Unterschied nehmen wir in Kauf.',
 'For every fixed-rate rung we show the <strong>break-even</strong>: the average call-money rate at which parking would have been just as good. Money invested later is marked "planned": its rate is not locked. Payouts that come back 30–90 days before a goal date are parked in a visible call-money rung; coupons and interest paid out during a product\'s life also earn call-money interest but aren\'t shown as separate rungs.': 'Für jede Stufe mit festem Zins zeigen wir den <strong>Break-even</strong>: den durchschnittlichen Tagesgeldzins, bei dem Parken genauso gut gewesen wäre. Geld, das später angelegt wird, ist als „geplant“ markiert: Sein Zins ist nicht festgeschrieben. Auszahlungen, die 30–90 Tage vor einem Zieldatum zurückkommen, werden in einer sichtbaren Tagesgeld-Stufe geparkt; Kupons und Zinsen, die während der Laufzeit eines Produkts ausgezahlt werden, verdienen ebenfalls Tagesgeldzinsen, erscheinen aber nicht als eigene Stufen.',
 '<strong>Re-investment in the ranking (two-stage valuation).</strong> A product whose payout comes back at least 90 days before the goal date is ranked with that payout re-invested in the best fixed-rate offer (fixed deposit, Bund or target-maturity ETF allowed for the goal) at the rates assumed for the payout date, if that beats call money. Without this, short terms would always look worse than they are, and "short now, lock in later" could never win. It is an approximation: one re-investment, a quick valuation, and tax on the extra interest at your position in that year. It is used for the ranking only; the actual re-investment is planned separately when the payout comes back. Planned payments don\'t use it (a future deposit isn\'t guaranteed).': '<strong>Wiederanlage im Ranking (zweistufige Bewertung).</strong> Ein Produkt, dessen Auszahlung mindestens 90 Tage vor dem Zieldatum zurückkommt, wird so bewertet, als würde diese Auszahlung im besten Festzinsangebot (Festgeld, Bundesanleihe oder Laufzeit-ETF, sofern für das Ziel erlaubt) zu den für den Auszahlungstag angenommenen Zinsen wieder angelegt, wenn das Tagesgeld schlägt. Ohne das sähen kurze Laufzeiten immer schlechter aus, als sie sind, und „jetzt kurz, später festschreiben“ könnte nie gewinnen. Es ist eine Näherung: eine Wiederanlage, eine schnelle Bewertung und Steuern auf die zusätzlichen Zinsen gemäß deiner Situation in dem Jahr. Sie dient nur dem Ranking; die tatsächliche Wiederanlage wird separat geplant, wenn die Auszahlung zurückkommt. Geplante Zahlungen nutzen sie nicht (eine künftige Anlage ist nicht garantiert).',
 "<strong>New accounts are decided for the whole plan.</strong> Deciding goal by goal, the first goal that opens an account would win: a bank or broker that serves the later goals better then fails the new-account hurdle. So we first collect the accounts the plan uses (and the ones the hurdle turned down with a gain), then compare every combination of up to four of them, with only those accounts allowed, by the whole plan's result minus the hurdle per new account. The best combination is used for all goals.": '<strong>Über neue Konten wird für den ganzen Plan entschieden.</strong> Bei einer Entscheidung Ziel für Ziel würde das erste Ziel gewinnen, das ein Konto eröffnet: Eine Bank oder ein Broker, der die späteren Ziele besser bedient, scheitert dann an der Hürde für neue Konten. Daher sammeln wir zuerst die Konten, die der Plan nutzt (und die, die von der Hürde trotz Gewinn abgelehnt wurden), und vergleichen dann jede Kombination aus bis zu vier davon, bei der nur diese Konten erlaubt sind, anhand des Ergebnisses des ganzen Plans abzüglich der Hürde je neuem Konto. Die beste Kombination gilt für alle Ziele.',
 'The method is greedy: it decides tranche by tranche and goal by goal and makes no claim to be optimal; the order of goals can change the result.': 'Das Verfahren ist gierig (greedy): Es entscheidet Tranche für Tranche und Ziel für Ziel und erhebt keinen Anspruch auf Optimalität; die Reihenfolge der Ziele kann das Ergebnis verändern.',
 'Interest rate risk: rate scenarios': 'Zinsänderungsrisiko: Zinsszenarien',
 'On "Interest rate risk" you describe a rate path: up to six moves on fixed dates (e.g. +25 bp in six months), drawn in the chart or typed in the table, and, optionally, a change of the whole curve from a date. It is your assumption, not a forecast.': 'Unter „Zinsänderungsrisiko“ beschreibst du einen Zinspfad: bis zu sechs Änderungen an festen Terminen (z. B. +25 Bp in sechs Monaten), im Diagramm gezeichnet oder in der Tabelle eingetragen, und optional eine Änderung der ganzen Kurve ab einem Datum. Das ist deine Annahme, keine Prognose.',
 '<strong>On top of your rate assumption.</strong> The moves add to "rates stay as today" or to "rates implied by today\'s market". With the forward rates, a move is a surprise against what the market already prices; the page shows how much the market expects by each date (forward 3-month rate minus today\'s).': '<strong>Zusätzlich zu deiner Zinsannahme.</strong> Die Änderungen kommen zu „Zinsen bleiben wie heute“ oder zu „vom heutigen Markt implizierte Zinsen“ hinzu. Mit Terminzinsen ist eine Änderung eine Überraschung gegenüber dem, was der Markt bereits einpreist; die Seite zeigt, wie viel der Markt bis zu jedem Datum erwartet (3-Monats-Terminzins minus heutiger Zins).',
 '<strong>Shapes.</strong> "ECB-style" moves the Nelson-Siegel slope factor: the full move at the short end, fading with maturity (about a quarter at 5 years). "Parallel" shifts all maturities equally. A curve change sets a change per maturity, linear in between. Moves add up and rates jump on their dates (step function).': '<strong>Formen.</strong> „Wie EZB-Schritt“ verschiebt den Steigungsfaktor der Nelson-Siegel-Kurve: die volle Änderung am kurzen Ende, mit der Laufzeit abnehmend (bei 5 Jahren etwa ein Viertel). „Parallel“ verschiebt alle Laufzeiten gleich. Eine Kurvenänderung legt eine Änderung je Laufzeit fest, linear dazwischen. Änderungen addieren sich, und die Zinsen springen an ihren Terminen (Treppenfunktion).',
 '<strong>Pass-through.</strong> Bunds and ETFs are market prices and follow a move fully. Bank rates follow partly. New 1-year deposits followed €STR by about 0.72 in the 2022–23 hikes and 0.86 in the 2023–25 cuts (Bundesbank MFI interest rate statistics), so fixed deposits use 0.8 by default. For call money the average bank passed on only about 0.13 and 0.05; the best offers, which the plan uses, move faster, but there is no data on them. 0.5 is an assumption. You can change both. Retail rates stay at 0 %% or above.': '<strong>Weitergabe.</strong> Bundesanleihen und ETFs sind Marktpreise und folgen einer Änderung vollständig. Bankzinsen folgen teilweise. Neue 1-Jahres-Einlagen folgten dem €STR bei den Erhöhungen 2022–23 mit etwa 0,72 und bei den Senkungen 2023–25 mit 0,86 (MFI-Zinsstatistik der Bundesbank), daher nutzt Festgeld standardmäßig 0,8. Beim Tagesgeld gab die durchschnittliche Bank nur etwa 0,13 bzw. 0,05 weiter; die besten Angebote, die der Plan nutzt, reagieren schneller, dazu gibt es aber keine Daten. 0,5 ist eine Annahme. Du kannst beide Werte ändern. Zinsen für Privatkunden bleiben bei 0 %% oder darüber.',
 "<strong>Your current plan in the scenario</strong> keeps its products, brokers, dates and amounts. What you hold or buy today keeps its terms and is held to maturity, so it has no price risk on the goal date (an early sale does: see the risk figures of each rung). Purchases planned for later, re-invested payouts and call money get the scenario's rates. Both worlds are valued with the same method and only the difference is added to the plan's own figures; taxes are recalculated in both.": '<strong>Dein aktueller Plan im Szenario</strong> behält seine Produkte, Broker, Termine und Beträge. Was du hältst oder heute kaufst, behält seine Konditionen und wird bis zur Fälligkeit gehalten, hat am Zieldatum also kein Kursrisiko (ein vorzeitiger Verkauf schon: siehe die Risikokennzahlen jeder Stufe). Später geplante Käufe, wieder angelegte Auszahlungen und Tagesgeld bekommen die Zinsen des Szenarios. Beide Welten werden mit derselben Methode bewertet, und nur die Differenz wird zu den eigenen Zahlen des Plans addiert; die Steuern werden in beiden neu berechnet.',
 '<strong>The plan for the scenario</strong> is the optimizer\'s result as if the path were certain (perfect foresight). We show it in three worlds (as assumed, your scenario, the opposite moves) and only suggest it if it gains at least your new-account hurdle in your scenario. Applying it makes the investment plan and "Track goals" use the scenario until you revert it. Moves whose date has passed no longer count: the new market data already has the actual rates.': '<strong>Der Plan für das Szenario</strong> ist das Ergebnis des Optimierers, als wäre der Pfad sicher (vollständige Voraussicht). Wir zeigen ihn in drei Welten (wie angenommen, dein Szenario, die entgegengesetzten Änderungen) und schlagen ihn nur vor, wenn er in deinem Szenario mindestens deine Hürde für neue Konten gewinnt. Wenn du ihn übernimmst, nutzen der Anlageplan und „Ziele verfolgen“ das Szenario, bis du es zurücksetzt. Änderungen, deren Datum vorbei ist, zählen nicht mehr: Die neuen Marktdaten enthalten bereits die tatsächlichen Zinsen.',
 '<strong>Market expectations.</strong> They are not built into the calculation. The button "What markets expect (ECB Watch)" opens <a href="https://ecb-watch.eu" rel="noopener">ecb-watch.eu</a> in a new window, a private project that derives probabilities for the next ECB decisions from €STR futures, so you can compare them with your own moves.': '<strong>Markterwartungen.</strong> Sie fließen nicht in die Berechnung ein. Der Knopf „Was die Märkte erwarten (ECB Watch)“ öffnet <a href="https://ecb-watch.eu" rel="noopener">ecb-watch.eu</a> in einem neuen Fenster, ein privates Projekt, das aus €STR-Futures Wahrscheinlichkeiten für die nächsten EZB-Entscheidungen ableitet, damit du sie mit deinen eigenen Änderungen vergleichen kannst.',
 "<strong>Building blocks.</strong> The page shows, per goal, which products of today's plan drop out, which come in and which change, on a time axis (rungs of the same product are merged into one block).": '<strong>Bausteine.</strong> Die Seite zeigt je Ziel auf einer Zeitachse, welche Produkte des heutigen Plans wegfallen, welche hinzukommen und welche sich ändern (Stufen desselben Produkts werden zu einem Block zusammengefasst).',
 '<strong>Limits.</strong> The comparison figure adds surpluses, shortfalls and money not needed for goals on different dates without discounting. The Basiszins for the Vorabpauschale stays at 3.2 %%. The optimizer is greedy, so small differences between the two plans can come from the order of decisions rather than from the rate view.': '<strong>Grenzen.</strong> Die Vergleichszahl addiert Überschüsse, Fehlbeträge und nicht für Ziele benötigtes Geld zu verschiedenen Terminen ohne Abzinsung. Der Basiszins für die Vorabpauschale bleibt bei 3,2 %%. Der Optimierer ist gierig (greedy), daher können kleine Unterschiede zwischen den beiden Plänen eher aus der Reihenfolge der Entscheidungen als aus der Zinssicht stammen.',
 '1. What counts: your money on your date': '1. Was zählt: dein Geld zu deinem Termin',
 "For every goal we compute what each eligible product is worth on the goal's earliest date, <strong>after fees and before tax</strong>: interest on the product's real schedule, order fees and bid-ask spreads at your cheapest broker, the dirty price for Bunds, yield to maturity minus running costs for ETFs. Money that matures before your date waits in call money. The highest value wins.": 'Für jedes Ziel berechnen wir, was jedes zulässige Produkt am frühesten Datum des Ziels wert ist, <strong>nach Gebühren und vor Steuern</strong>: Zinsen nach dem tatsächlichen Zahlungsplan des Produkts, Ordergebühren und Geld-Brief-Spannen beim günstigsten Broker, der Dirty Price (inkl. Stückzinsen) bei Bundesanleihen, Rendite bis zur Fälligkeit minus laufende Kosten bei ETFs. Geld, das vor deinem Termin fällig wird, wartet auf dem Tagesgeld. Der höchste Wert gewinnt.',
 'Ties go to the better rating, then an account you already have, then automatic tax deduction, then German deposit insurance. When two options are within 0.05 percentage points a year, the one with less tax in your year-by-year allowance situation wins.': 'Bei Gleichstand entscheidet das bessere Rating, dann ein Konto, das du schon hast, dann der automatische Steuerabzug, dann die deutsche Einlagensicherung. Liegen zwei Optionen weniger als 0,05 Prozentpunkte pro Jahr auseinander, gewinnt die, bei der du gemäß deiner Freibetragssituation Jahr für Jahr weniger Steuern zahlst.',
 '2. What is eligible': '2. Was zulässig ist',
 '<strong>Liquid goals</strong> (cash within a few days): call money and money-market ETFs.': '<strong>Liquide Ziele</strong> (Geld innerhalb weniger Tage): Tagesgeld und Geldmarkt-ETFs.',
 '<strong>Semi-liquid goals</strong>: additionally Bunds and target-maturity ETFs, with their price risk shown.': '<strong>Teilweise liquide Ziele</strong>: zusätzlich Bundesanleihen und Laufzeit-ETFs, mit Anzeige ihres Kursrisikos.',
 "<strong>Locked goals</strong>: additionally fixed deposits (usually can't be ended early).": '<strong>Gebundene Ziele</strong>: zusätzlich Festgeld (meist nicht vorzeitig kündbar).',
 'Every product must pay out on or before your earliest date.': 'Jedes Produkt muss spätestens an deinem frühesten Datum auszahlen.',
 'Deposits only in countries rated at least A- and only with known statutory deposit insurance, up to €100,000 per bank. In your investment universe you can raise the rating, leave out countries, asset types (except call money) or deposits without automatic tax deduction.': 'Einlagen nur in Ländern mit einem Rating von mindestens A- und nur mit bekannter gesetzlicher Einlagensicherung, bis €100.000 je Bank. In deinem Anlageuniversum kannst du das Rating anheben und Länder, Anlagearten (außer Tagesgeld) oder Einlagen ohne automatischen Steuerabzug ausschließen.',
 'Target-maturity ETFs: euro government bonds only (at least 90 %%), a published yield to maturity from the issuer, average rating at least A-, at most 25 %% rated BBB or below, and a listing on a German exchange. Corporate-bond ETFs are excluded (credit risk).': 'Laufzeit-ETFs: nur Euro-Staatsanleihen (mindestens 90 %%), eine vom Anbieter veröffentlichte Rendite bis zur Fälligkeit, ein durchschnittliches Rating von mindestens A-, höchstens 25 %% mit BBB oder schlechter bewertet und eine Notierung an einer deutschen Börse. Unternehmensanleihen-ETFs sind ausgeschlossen (Kreditrisiko).',
 'Money-market ETFs: euro funds listed in Germany; synthetic (swap-based) funds are allowed and labelled.': 'Geldmarkt-ETFs: Euro-Fonds mit Notierung in Deutschland; synthetische (swapbasierte) Fonds sind erlaubt und gekennzeichnet.',
 'A new account is only suggested if it earns at least your hurdle (default €25) more than the best option at accounts you already have. You can also cap the total number of accounts.': 'Ein neues Konto wird nur vorgeschlagen, wenn es mindestens deine Hürde (Standard €25) mehr bringt als die beste Option bei Konten, die du schon hast. Du kannst auch die Gesamtzahl der Konten begrenzen.',
 '2b. How money is allocated': '2b. Wie das Geld verteilt wird',
 'Money arrives in tranches: starting capital today, monthly savings invested every quarter (and just before a goal date), every planned income on its date, and maturities that come back more than 90 days before a goal.': 'Geld kommt in Tranchen: das Startkapital heute, die monatliche Sparrate, die jedes Quartal (und kurz vor einem Zieldatum) angelegt wird, jede geplante Einnahme an ihrem Datum und Fälligkeiten, die mehr als 90 Tage vor einem Ziel zurückkommen.',
 'Each tranche goes to the goal with the <strong>earliest date</strong> first. A lower-priority goal only gets money that higher-priority goals can spare: their remaining need must still be covered by certain future money.': 'Jede Tranche geht zuerst an das Ziel mit dem <strong>frühesten Datum</strong>. Ein Ziel mit niedrigerer Priorität bekommt nur Geld, das die Ziele mit höherer Priorität entbehren können: Ihr restlicher Bedarf muss weiterhin durch sicheres künftiges Geld gedeckt sein.',
 '<strong>Planned payments come first and are guaranteed</strong> on a strict basis: floating interest counts at 0 %%, no ETFs, and the money is back at least 5 business days before the payment.': '<strong>Geplante Zahlungen kommen zuerst und sind garantiert</strong>, nach strengen Regeln: Variable Zinsen zählen mit 0 %%, keine ETFs, und das Geld ist mindestens 5 Bankarbeitstage vor der Zahlung zurück.',
 'Income you mark as uncertain never funds essential goals or planned payments.': 'Einnahmen, die du als unsicher markierst, finanzieren nie wichtige Ziele oder geplante Zahlungen.',
 'Goals are sized after tax; the extra monthly saving needed is found by re-running the whole plan.': 'Ziele werden nach Steuern bemessen; die zusätzlich nötige monatliche Sparrate wird durch erneutes Berechnen des ganzen Plans ermittelt.',
 "3. What we deliberately don't count": '3. Was wir bewusst nicht einrechnen',
 'Moving on to the next bonus offer when one ends (rate hopping): the plan assumes you stay at the base rate.': 'Wechsel zum nächsten Aktionsangebot, wenn eines endet (Zinshopping): Der Plan nimmt an, dass du beim Basiszins bleibst.',
 'Rate changes: see the base case above. We show what a 1 pp lower call-money rate would cost, and what bonds would lose if sold early after rates rose by 1 or 2 pp.': 'Zinsänderungen: siehe den Basisfall oben. Wir zeigen, was ein um 1 Prozentpunkt niedrigerer Tagesgeldzins kosten würde und was Anleihen bei einem vorzeitigen Verkauf verlieren würden, nachdem die Zinsen um 1 oder 2 Prozentpunkte gestiegen sind.',
 'Changes to broker conditions (fees, interest on cash) after our last check against the price lists on 7 Dec 2026.': 'Änderungen der Broker-Konditionen (Gebühren, Zinsen auf Guthaben) nach unserer letzten Prüfung anhand der Preisverzeichnisse am 7. Dez. 2026.',
 '4. Taxes': '4. Steuern',
 "Interest, coupons, ETF advance lump sums (Vorabpauschale, 2026 Basiszins 3.20 %%) and gains are assigned to calendar years. Your saver's allowance (€1,000, or €2,000 for joint assessment) is applied per year; the rest is taxed at 26.375 %% (with church tax about 28 %%), 0 %% with an NV certificate, or your personal rate. Bund accrued interest paid on purchase counts as negative income. Banks without automatic tax deduction are labelled: their interest goes into your tax return.": 'Zinsen, Kupons, Vorabpauschalen von ETFs (Basiszins 2026: 3,20 %%) und Gewinne werden Kalenderjahren zugeordnet. Dein Sparerpauschbetrag (€1.000, bei Zusammenveranlagung €2.000) wird pro Jahr angewendet; der Rest wird mit 26,375 %% besteuert (mit Kirchensteuer etwa 28 %%), mit NV-Bescheinigung mit 0 %% oder mit deinem persönlichen Steuersatz. Beim Kauf gezahlte Stückzinsen von Bundesanleihen zählen als negative Einnahmen. Banken ohne automatischen Steuerabzug sind gekennzeichnet: Ihre Zinsen gehören in deine Steuererklärung.',
 '5. Ads and affiliate links never change the ranking': '5. Werbung und Affiliate-Links ändern das Ranking nie',
 'The optimizer only reads our curated product snapshot. Sponsored offers from banks appear in labelled ad slots ("Anzeige · Sponsored") and never enter the calculation. Some links to providers are affiliate links: we may earn a commission. They are attached after the ladder is calculated, and automated tests check that changing them never changes a ladder.': 'Der Optimierer liest nur unseren kuratierten Produkt-Snapshot. Gesponserte Angebote von Banken erscheinen in gekennzeichneten Werbeplätzen („Anzeige · Sponsored“) und fließen nie in die Berechnung ein. Manche Links zu Anbietern sind Affiliate-Links: Wir erhalten möglicherweise eine Provision. Sie werden erst nach der Berechnung der Zinstreppe hinzugefügt, und automatisierte Tests prüfen, dass ihre Änderung nie eine Zinstreppe verändert.',
 '6. Backtest %(period)s': '6. Backtest %(period)s',
 'descriptive': 'beschreibend',
 '<strong>Descriptive only:</strong> overlapping windows, MFI averages, one rate cycle. It does not test the kill criterion statistically; a redesign (independent windows, investable legs, longer history) is planned.': '<strong>Nur beschreibend:</strong> überlappende Zeitfenster, MFI-Durchschnitte, ein Zinszyklus. Das Abbruchkriterium wird damit nicht statistisch getestet; eine Überarbeitung (unabhängige Zeitfenster, investierbare Vergleichsanlagen, längere Historie) ist geplant.',
 'Data': 'Daten',
 'Product snapshot as of <strong>%(d)s</strong> (%(n)s products, demo subset).': 'Produkt-Snapshot vom <strong>%(d)s</strong> (%(n)s Produkte, Demo-Auswahl).',
 'Product snapshot as of <strong>%(d)s</strong> (%(n)s products).': 'Produkt-Snapshot vom <strong>%(d)s</strong> (%(n)s Produkte).',
 'Deposits and call money: Finanzfluss comparison pages (data by Biallo), one-off snapshot. Bunds and yield curve: Deutsche Bundesbank and Finanzagentur. €STR: ECB. €STR swap curve: indicative mids from bluegamma.io as of 11 Nov 2026 (sample values). ETF yields: issuer factsheets and product pages (Amundi, iShares). Broker fees: comparison sites, checked against the price lists on 7 Dec 2026. Sample data for a university project, not for investment decisions.': 'Einlagen und Tagesgeld: Vergleichsseiten von Finanzfluss (Daten von Biallo), einmaliger Snapshot. Bundesanleihen und Zinsstrukturkurve: Deutsche Bundesbank und Finanzagentur. €STR: EZB. €STR-Swapkurve: indikative Mittelkurse von bluegamma.io vom 11. Nov. 2026 (Beispielwerte). ETF-Renditen: Factsheets und Produktseiten der Anbieter (Amundi, iShares). Brokergebühren: Vergleichsseiten, am 7. Dez. 2026 mit den Preisverzeichnissen abgeglichen. Beispieldaten für ein Universitätsprojekt, nicht für Anlageentscheidungen.',
 'ETF eligibility (%(n)s funds)': 'ETF-Zulässigkeit (%(n)s Fonds)',
 'Fund': 'Fonds',
 'YTM': 'Rendite',
 'Eligible': 'Zulässig',
 'yes': 'ja',
 'no': 'nein',
 'Back to your investment plan': 'Zurück zu meiner Investmentstrategie',
 'Back': 'Zurück',

 # --- templates/planner/_backtest.html: fill in the German text. Empty '' = English is shown. ---
 'Each start month locks a fixed rate for 12 or 24 months and compares it with a floating rate over the same months. Numbers are percentage points per year (gross); "taxed" assumes the interest is above your allowance.': 'Jeder Startmonat schreibt einen festen Zins für 12 oder 24 Monate fest und vergleicht ihn mit einem variablen Zins über dieselben Monate. Die Werte sind Prozentpunkte pro Jahr (brutto); „versteuert“ nimmt an, dass die Zinsen über deinem Freibetrag liegen.',
 '%(horizon)s-month horizon': '%(horizon)s-Monats-Horizont',
 '(start months %(starts)s)': '(Startmonate %(starts)s)',
 'Fixed vs floating': 'Fest gegen variabel',
 'Average': 'Durchschnitt',
 'Range': 'Spanne',
 '&gt; %(pp)s pp': '&gt; %(pp)s Pp',
 '&gt; %(pp)s pp taxed': '&gt; %(pp)s pp versteuert',
 'Bank deposit vs passive saver': 'Bankeinlage gegen passiven Sparer',
 '(average overnight rate, incl. current accounts)': '(durchschnittlicher Tagesgeldzins, inkl. Girokonten)',
 'Bank deposit vs rate-tracking call money': 'Bankeinlage gegen zinsfolgendes Tagesgeld',
 'Bund vs rate-tracking call money': 'Bundesanleihe gegen zinsfolgendes Tagesgeld',
 'Bank deposit, by start period': 'Bankeinlage nach Startzeitraum',
 'vs passive saver': 'gegen passiven Sparer',
 'vs €STR': 'gegen €STR',

 # --- templates/ads/_slot.html (ad box on the investment plan): fill in the German text. ---
 # 'Ads never influence your ladder.' is already translated above.
 'View offer →': 'Angebot anzeigen',
 '%(n)s months': '%(n)s Monate',
 "Data: German MFI interest-rate statistics for households (new business; ECB/Deutsche Bundesbank), €STR (ECB), Bund zero-coupon yields (Bundesbank), %(period)s. MFI rates are averages over all banks, so they sit below the best offers that the optimizer looks for, which makes this conservative for the deposit leg. €STR stands in for a call-money account that passes on ECB rates in full. Retail accounts did not go negative in 2020–2021, so the deposit's lead over €STR in that period is overstated. Promo-rate hopping can't be backtested: there is no history of promotional rates.": 'Daten: MFI-Zinsstatistik für private Haushalte in Deutschland (Neugeschäft; EZB/Deutsche Bundesbank), €STR (EZB), Nullkuponrenditen von Bundesanleihen (Bundesbank), %(period)s. MFI-Zinsen sind Durchschnitte über alle Banken und liegen daher unter den besten Angeboten, die der Optimierer sucht; für die Einlagenseite ist das also konservativ. €STR steht für ein Tagesgeldkonto, das EZB-Zinsen vollständig weitergibt. Privatkonten wurden 2020–2021 nicht negativ, daher ist der Vorsprung der Einlage gegenüber €STR in diesem Zeitraum überzeichnet. Zinshopping mit Aktionszinsen lässt sich nicht backtesten: Es gibt keine Historie von Aktionszinsen.',

 # --- ads/models.py: fill in the German text. Empty '' = English is shown. ---
 'Fixed deposit (Festgeld)': 'Festgeld',
 'Call money (Tagesgeld)': 'Tagesgeld',
 'German government bond (Bund)': 'Bundesanleihe',
 'Target-maturity bond ETF': 'Target-Maturity Anleihe ETF',

 # --- planner/backtest.py: fill in the German text. Empty '' = English is shown. ---
 'Zero rates (start 2020–2021)': 'Nullzinsen (Start 2020–2021)',
 'Rate hikes (start Jan 2022 – Sep 2023)': 'Zinserhöhungen (Start Jan 2022 – Sep 2023)',
 'Peak and cuts (start Oct 2023 onwards)': 'Hoch und Senkungen (Start ab Okt 2023)',

 # --- planner/ladder_view.py: fill in the German text. Empty '' = English is shown. ---
 'at maturity': 'Laufzeitende',
 'yearly': 'jährlich',
 'twice a year': 'zweimal jährlich',
 'quarterly': 'quartalsweise',
 'monthly': 'monatlich',
 'deducted automatically (exemption order possible)': 'automatisch einbehalten (Freistellungsaufträge möglich)',
 'not deducted: declare in your tax return': 'nicht automatisch einbehalten: Steuererklärung nötig',
 'unknown: assume tax return needed': 'unbekannt: Schätzung des Steuersatzen notwendig',
 'your purchase': 'Dein Kauf',
 'planned, %(basis)s': 'geplant, %(basis)s',
 "today's quote": 'Heutige Konditionen',
 'Provider': 'Anbieter',
 'Interest rate': 'Zinssatz',
 'Term & maturity': 'Laufzeit',
 'via %(provider)s': 'über %(provider)s',
 'variable, follows €STR': 'variabel, folgt €STR',
 'variable': 'variabel',
 '%(rate)s %% p.a.': '%(rate)s %% p. a.',
 'no fixed term': 'keine feste Laufzeit',
 'fixed for the term': 'fixiert für Laufzeit',
 '%(basis)s; today %(rate)s %%': '%(basis)s; heute %(rate)s %%',
 'matures %(date)s': 'Läuft aus am %(date)s',
 '%(basis)s; before %(ter)s %% TER': '%(basis)s; bevor %(ter)s %% TER',
 'Yield to maturity': 'Rendite bis zur Fälligkeit',
 'in %(n)s months': 'in %(n)s Monaten',
 'Return (indicative)': 'Ertrag (indikativ)',
 '≈ €STR − TER, variable': '≈ €STR − TER, variabel',
 'sale settles in 2 business days': 'Transaktion wird in 2 Werktagen durchgeführt',
 'from money available now': 'von jetzt verfügbarem Geld',
 'from monthly savings': 'von monatlicher Sparrate',
 're-invested payout': 'Reinvestierte Auszahlung',
 'Investment date': 'Investitionsdatum',
 'already bought': 'bereits gekauft',
 'buy now': 'jetzt kaufen',
 'planned, not locked': 'geplant, noch nicht fest',
 'Platform': 'Plattform',
 'Your current account': 'Dein Girokonto',
 'broker, new account needed': 'Broker, neuer Account',
 'broker, you have this account': 'Broker, existierender Account',
 'deposit platform for %(issuer)s, new account needed': 'Einlagenplattform für %(issuer)s, neuer Account',
 'deposit platform for %(issuer)s, you have this account': 'Einlagenplattform für %(issuer)s, existierender Account',
 'directly at the bank, new account needed': 'direkt bei der Bank, neuer Account',
 'directly at the bank, you have this account': 'direkt bei der Bank, existierender Account',
 'Held: you bought this on %(date)s': 'Bestand: gekauft am %(date)s',
 "Firm: bought today at today's terms": 'Neu: heute gekauft',
 'Planned for %(month)s %(basis)s (not locked)': 'Geplant für %(month)s %(basis)s (nicht fix)',
 'Broker conditions': 'Broker Konditionen',
 'nominal': 'nominal',
 'effective': 'effektiv',
 'Rate basis': 'Zinsbasis',
 '%(basis)s, %(day_count)s': '%(basis)s, %(day_count)s',
 '%(n)s× a year': '%(n)s× pro Jahr',
 'Interest paid': 'Zinsen gezahlt',
 '%(payout)s, compounded': '%(payout)s, thesauriert',
 '%(payout)s, paid out': '%(payout)s, ausgezahlt',
 'Minimum / maximum': 'Minimum / Maximum',
 '%(min)s / %(max)s': '%(min)s / %(max)s',
 'none': 'nichts',
 'Deposit insurance': 'Einlagensicherung',
 '%(country)s: statutory, up to €%(limit)s per bank': '%(country)s: gesetzlich, bis zu €%(limit)s pro Bank',
 'Country rating (S&P)': 'Länderrating (S&P)',
 'Early exit': 'Vorzeitiger Ausstieg',
 'usually not possible before maturity': 'meist nicht vor Laufzeitende möglich',
 'Rate assumption': 'Zinsannahme',
 'Coupon': 'Kupon',
 '%(rate)s %% yearly': '%(rate)s %% jährlich',
 'Redemption': 'Rückzahlung',
 'at 100 %% on the maturity date': '100 %% zum Laufzeitende',
 'Price paid': 'Gezahlter Preis',
 '%(price)s %% clean + accrued interest (T+2)': '%(price)s %% clean + aufgelaufene Zinsen (T+2)',
 'At fund maturity': 'Zum Laufzeitende',
 'pays out, then the fund closes': 'auszahlung, die Einlage wird geschlossen',
 'Yield as of': 'Stand der Zinsen',
 '%(date)s (issuer)': '%(date)s (Herausgeber)',
 'Running costs (TER)': 'Laufende Kosten (TER)',
 'Share class': 'Anteilsklasse',
 'accumulating': 'thesaurierend',
 'distributing': 'ausschüttend',
 'Average rating': 'Durchschn. Rating',
 'Model': 'Modell',
 'Return basis': 'Ertragsbasis',
 '€STR − TER (indicative)': '€STR − TER (indikativ)',
 'Replication': 'Replikation',
 'Fees and spreads': 'Gebühren & Spreads',
 'Value on goal date': 'Wert zum Zieltag',
 'Pays out': 'Zahlt aus',
 '%(amount)s on %(date)s, then parked in call money': '%(amount)s zum %(date)s, danach als Tagesgeld',
 '%(amount)s on %(date)s, then re-invested': '%(amount)s zum %(date)s, danach reinvestiert',
 'Rate over the period': 'Zins während der Laufzeit',
 '%(rate)s %% p.a. after fees': '%(rate)s %% p.a. nach Kosten',
 'Break-even': 'Break-even',
 'Call money would have to average at least %(rate)s %% p.a. until %(date)s to beat this': 'Tagesgeld müsste durchschn. mind. mit %(rate)s %% p.a. bis %(date)s verzinst werden, um ertragreicher zu sein',
 'Price risk': 'Preisrisiko',
 '€0 if held to maturity; selling early (%(date)s) after +1 pp: %(loss1)s, +2 pp: %(loss2)s': '€0, wenn es bis Laufzeitende gehalten wird; bei früherem Verkauf (%(date)s) nach +1 pp: %(loss1)s, +2 pp: %(loss2)s',
 'Price risk if sold early': 'Preisrisiko, bei früherem Verkauf',
 '%(date)s: rates +1 pp %(loss1)s, +2 pp %(loss2)s': '%(date)s: Zinsen +1 pp %(loss1)s, +2 pp %(loss2)s',
 'Estimated tax': 'Geschätzte Steuern',
 '%(label)s (uncertain)': '%(label)s (unsicher)',

 # --- planner/models.py: fill in the German text. Empty '' = English is shown. ---
 'Monthly saving %(month)s': 'Monatl. Sparrate %(month)s',
 'Bought: %(name)s (%(issuer)s)': 'Gekauft: %(name)s (%(issuer)s)',
 'Paid out: %(name)s (%(issuer)s)': 'Ausgezahlt: %(name)s (%(issuer)s)',
 'Goal: %(goal)s': 'Ziel: %(goal)s',

 # --- planner/optimizer.py: fill in the German text. Empty '' = English is shown. ---
 'Current account': 'Girokonto',
 'Deposit insurance as when you bought it': 'Einlagensicherung wie zum Zeitpunkt des Kaufs',
 '%(issuer)s – %(name)s via %(broker)s': '%(issuer)s – %(name)s über %(broker)s',
 '%(issuer)s – %(name)s': '%(issuer)s – %(name)s',
 'Highest value after fees and tax on %(date)s among %(n)s options in our data: €%(value)s from €%(amount)s (€%(after_tax)s after tax).': 'Höchster Wert nach Gebühren und Steuern am %(date)s unter %(n)s Optionen in unseren Daten: €%(value)s von €%(amount)s (€%(after_tax)s nach Steuern).',
 'Includes about €%(amount)s from re-investing the payout at a fixed rate until the goal date (instead of call money).': 'Beinhaltet ca. €%(amount)s von reinvestierten Auszahlungen zu einem festen Zins bis zum Zieldatum (anstatt Tagesgeld).',
 'A new account (%(account)s) would add only €%(gain)s, below your €%(hurdle)s hurdle.': 'Ein neuer Account (%(account)s) würde zusätzlich nur €%(gain)s bringen, unter deiner Account-Grenze (€%(hurdle)s).',
 'your account limit is reached': 'dein Accountlimit ist erreicht',
 'needs a new account and adds only €%(gain)s (hurdle €%(hurdle)s)': 'Benötigt einen neuen Account und bringt nur €%(gain)s (Grenze €%(hurdle)s)',
 'practically equal (< 0.05 pp a year)': 'ca. equivalent (< 0.05 pp pro Jahr)',
 '€%(amount)s less after fees and tax': '€%(amount)s weniger nach Gebühren & Steuern',
 "at your rate scenario's rates": 'beim Zinssatz deines Szenarios',
 'at forward rates': 'bei Forward-Zinssätzen',
 "at today's rates": 'bei heutigen Zinsen',
 'You hold this since %(date)s': 'im Portfolio seit %(date)s',
 'New account: %(account)s': 'Neuer Account: %(account)s',
 'Tax return needed': 'Steuererklärung notwendig',
 'Tax deduction unknown: tax return likely': 'Steuerabzug unbekannt: Steuererklärung wahrscheinlich',
 'Deposit insurance %(country)s up to €%(limit)s': 'Einlagensicherung %(country)s bis zu €%(limit)s',
 'Variable rate: offer rate for its guarantee period, then the typical market rate, following the forward curve': 'Variabler Zins: Angebotszins für den Garantiezeitraum, danach der typische Marktzins entsprechend der Forward-Kurve',
 'Variable rate: offer rate for its guarantee period, then the typical market rate': 'Variabler Zins: Angebotszins für den Garantiezeitraum, danach der typische Marktzins',
 'Sample conditions, not verified': 'Beispielbedingungen, nicht verifiziert',
 'Rate for new customers only': 'Zins nur für neue Kunden',
 'Rate for new money only': 'Zins nur für neues Geld',
 'Promo %(rate)s %% for %(months)s months not counted': 'Promo %(rate)s %% für %(months)s Monate nicht gezählt',
 'Sale settles in 2 business days (T+2)': 'Verkauf wird in 2 Werktagen abgewickelt (T+2)',
 'Synthetic (swap-based) replication': 'Synthetisch (swap-based) Replikation',
 'Average rating %(rating)s': 'Durchschn. Rating %(rating)s',
 'Fund yield as of %(date)s': 'Zins Stand %(date)s',
 '%(broker)s conditions not verified': '%(broker)s Konditionen nicht verifiziert',
 'Monthly savings %(months)s': 'Monatl. Sparrate %(months)s',
 'Parked in call money from %(type)s': 'Im Tagesgeld von %(type)s',
 'Re-invested from %(type)s': 'Reinvestiert von %(type)s',
 '%(type)s matures': '%(type)s läuft aus',
 'Already invested': 'Bereits investiert',
 'You bought this on %(date)s; payout as expected at purchase.': 'Gekauft am %(date)s; Auszahlung wie erwartet ',
 'minimum order €%(amount)s': 'minimum Order €%(amount)s',
 'Income: %(label)s': 'Einkommen: %(label)s',
 'Payment: %(label)s': 'Zahlung: %(label)s',
 'Invest: %(label)s': 'Investieren: %(label)s',
 'Back from investments for “%(goal)s”': 'Von Investitionen zurückerhalten für “%(goal)s”',
 'Vorabpauschale tax at %(institution)s': 'Vorabpauschale bei %(institution)s',
 'One-time payment: %(label)s': 'Einmalzahlung: %(label)s',
 'One-time payment: %(label)s (uncertain)': 'Einmalzahlung: %(label)s (unsicher)',
 'Payout of %(label)s': 'Auszahlung von %(label)s',
 'Payout of an earlier investment': 'Auszahlung einer früheren Investition',
 '%(payment)s (%(goal)s)': '%(payment)s (%(goal)s)',
 'From %(label)s': 'Von %(label)s',
 'Invest for “%(goal)s”: %(label)s': 'Investieren für “%(goal)s”: %(label)s',
 'Park in call money for “%(goal)s”: %(label)s': 'Im Tagesgeld geparkt für “%(goal)s”: %(label)s',
 'Re-invest for “%(goal)s”: %(label)s': 'Reinvestiert für “%(goal)s”: %(label)s',
 '%(item)s (planned)': '%(item)s (geplant)',
 'Pay: %(goal)s': 'Zahlen: %(goal)s',
 'Planned payment (one-time)': 'Geplante Einmalzahlung',
 'Your goal': 'Dein Ziel',
 'Vorabpauschale at %(institution)s: keep cash in the clearing account': 'Vorabpauschale bei %(institution)s: behalte etwas Guthaben dort',
 'Tax on fund holdings': 'Steuer auf Positionen',
 'Check your exemption orders (Freistellungsaufträge) for %(year)s': 'Überprüfe deine Freistellungsaufträge für %(year)s',
 'Yearly reminder': 'Jährliche Erinnerung',
 'Rates are from %(date)s, more than 7 days old.': 'Zinsen sind von %(date)s, mehr als 7 Tage alt',
 'Your current account would go below zero at some point; see the cash-flow ledger.': 'Dein Kontostand würde zu einem Zeitpunkt negativ werden; sieh im Cash-Flow Kalender nach.',
 "The planned payment “%(name)s” on %(date)s isn't fully guaranteed: €%(amount)s missing.": 'Die geplante Zahlung “%(name)s” am %(date)s kann nicht garantiert werden: es fehlen €%(amount)s.',

 # --- planner/rate_risk.py: fill in the German text. Empty '' = English is shown. ---
 'fixed-rate share %(a)s → %(b)s': 'Festzins-Anteil %(a)s → %(b)s',
 'average fixed term %(a)s → %(b)s years': 'Durchschn. Laufzeit %(a)s → %(b)s Jahre',
 'first lock-in %(a)s → %(b)s': 'Erster lock-in %(a)s → %(b)s',
 'products %(a)s → %(b)s': 'Produkte %(a)s → %(b)s',
 'Fixed deposit %(months)s m · %(account)s': 'Festgeld %(months)s m · %(account)s',
 'Bund %(month)s': 'Bundesanleihe %(month)s',
 'ETF %(year)s · %(issuer)s': 'ETF %(year)s · %(issuer)s',
 'Money-market ETF · %(provider)s': 'Geldmarkt-ETF · %(provider)s',
 'Call money · %(provider)s': 'Tagesgeld · %(provider)s',

 # --- planner/universe.py: fill in the German text. Empty '' = English is shown. ---
 'Overnight (%(name)s)': 'Tagesgeld (%(name)s)',
 '%(n)s year': '%(n)s Jahr',
 '%(n)s years': '%(n)s Jahre',

 # --- planner/valuation.py: fill in the German text. Empty '' = English is shown. ---
 '%(rate)s %% until %(date)s, then the typical call-money rate (%(market)s %% today) moving with €STR': '%(rate)s %% bis %(date)s, danach der typische Tagesgeldsatz (%(market)s %% heute), an den €STR angepasst',
 '%(rate)s %% until %(date)s, then the typical call-money rate (%(market)s %% today)': '%(rate)s %% bis %(date)s, danach der typische Tagesgeldsatz (%(market)s %% heute)',
 'Fixed deposit matures': 'Festgeld läuft aus',
 'Bund redeemed at par': 'Bund zum Nennwert aufgelöst',
 'YTM − TER for %(years)s years, then money-market rate until maturity (fund holds cash)': 'YTM − TER für %(years)s Jahre, danach Geldmarkt-Zins bis zum Laufzeitende',
 'ETF matures and pays out': 'ETF läuft aus und zahlt aus',

 # --- products/models.py: fill in the German text. Empty '' = English is shown. ---
 'German government bond': 'Deutsche Staatsanleihe',

 # --- products/texts.py: fill in the German text. Empty '' = English is shown. ---
 'not a EUR fund': 'kein EUR Produkt',
 'no published issuer yield to maturity': 'kein veröffentlichter Yield to Maturity des Herausgeber',
 'not listed on a German exchange (per listing data)': 'nicht auf einer deutschen Börse gelistet',
 'EUR money-market ETF, €STR-linked': 'EUR Geldmarkt ETF, €STR-linked',
 'money-market fund, not verified as exchange-traded ETF': 'Geldmarktfond, nicht verifiziert als börsengehandelter ETF',
 'French PEA wrapper fund': 'Französischer PEA Wrapper Fund',
 'corporate bonds (credit risk, excluded by concept)': 'Unternehmensanleihe (Kreditrisiko; ausgeschlossen)',
 'corporate bonds': 'Unternehmensanleihe',
 'government share below %(pct)s %%': 'Staatsanteil unter %(pct)s %%',
 'average rating %(rating)s below %(minimum)s': 'Durchschn. Rating %(rating)s unter %(minimum)s',
 'share rated BBB or below above %(pct)s %%': 'Anteil des als BBB oder niedriger bewerten ist über %(pct)s %%',
 'government ≥ %(gov)s %%, average %(rating)s, BBB or below ≤ %(bbb)s %%': 'Staat ≥ %(gov)s %%, durchschn. %(rating)s, BBB oder niedriger ≤ %(bbb)s %%',
 # --- hosted demo (access gate, legal pages, account deletion, limits) ---
 'Delete my account': 'Konto löschen',
 "This deletes your login and everything stored for it: goals, budget, planned payments, bank data, investments and settings. It can't be undone.": 'Damit werden Ihr Login und alles dazu Gespeicherte gelöscht: Ziele, Budget, geplante Zahlungen, Bankdaten, Anlagen und Einstellungen. Das lässt sich nicht rückgängig machen.',
 'Delete account and data': 'Konto und Daten löschen',
 'Privacy': 'Datenschutz',
 'Legal notice': 'Impressum',
 'University demo, hosted for a few weeks for testing. Not investment advice. Rates and offers shown are illustrative. Sponsored offers are labelled “Anzeige · Sponsored” and never influence the calculated ladder.': 'Universitäts-Demo, für einige Wochen zum Testen online. Keine Anlageberatung. Die gezeigten Zinsen und Angebote sind beispielhaft. Gesponserte Angebote sind als „Anzeige · Sponsored“ gekennzeichnet und beeinflussen die berechnete Zinstreppe nie.',
 'Access code': 'Zugangscode',
 'Private demo': 'Private Demo',
 'Zinstreppe is a university project, shared for a few weeks with friends, family and the supervisor. Please enter the access code you received with the link.': 'Zinstreppe ist ein Universitätsprojekt, das für einige Wochen mit Freunden, Familie und dem Betreuer geteilt wird. Bitte geben Sie den Zugangscode ein, den Sie mit dem Link erhalten haben.',
 'Continue': 'Weiter',
 'Your password': 'Ihr Passwort',
 'That password is not right.': 'Das Passwort stimmt nicht.',
 "Admin accounts can't be deleted here.": 'Admin-Konten können hier nicht gelöscht werden.',
 'Your account and all its data have been deleted.': 'Ihr Konto und alle zugehörigen Daten wurden gelöscht.',
 'That access code is not right.': 'Der Zugangscode stimmt nicht.',
 'At most %(years)s years ahead.': 'Höchstens %(years)s Jahre in der Zukunft.',
 'You can have at most %(n)s of these. Delete one first.': 'Davon sind höchstens %(n)s möglich. Löschen Sie zuerst einen Eintrag.',
 'At most %(years)s years back.': 'Höchstens %(years)s Jahre zurück.',
 'Pick a date within %(years)s years of today.': 'Wählen Sie ein Datum innerhalb von %(years)s Jahren um heute.',
 'Welcome to Zinstreppe': 'Willkommen bei Zinstreppe',
 'Zinstreppe turns your life goals into an investment plan: what to put where, and when. This short tour shows you the main parts. You can leave at any time and reopen it with the ? button at the top.': 'Zinstreppe macht aus deinen Lebenszielen einen Anlageplan: was du wann wohin legst. Diese kurze Tour zeigt dir die wichtigsten Bereiche. Du kannst sie jederzeit beenden und mit dem ?-Knopf oben wieder öffnen.',
 '1. Tell us what you are saving for and how much you can save. 2. We build a bond ladder: your money goes into fixed deposits, German government bonds (Bunds) and bond ETFs that pay out just before each goal is due. 3. You follow the plan and confirm what you did.': '1. Sag uns, wofür du sparst und wie viel du zurücklegen kannst. 2. Wir bauen eine Zinstreppe: Dein Geld geht in Festgeld, Bundesanleihen (Bunds) und Anleihe-ETFs, die kurz vor dem jeweiligen Ziel fällig werden. 3. Du folgst dem Plan und bestätigst, was du getan hast.',
 'Comparison, not advice': 'Vergleich, keine Beratung',
 'Zinstreppe compares products and calculates with rates and tax rules as we know them. It is not investment or tax advice, and the figures can be wrong or out of date.': 'Zinstreppe vergleicht Produkte und rechnet mit Zinsen und Steuerregeln nach unserem Stand. Es ist keine Anlage- oder Steuerberatung, und die Zahlen können falsch oder veraltet sein.',
 'Three steps': 'Drei Schritte',
 'Setup has three steps: your goals, your budget and a summary. You are on step 1. Click a step to jump there.': 'Die Einrichtung hat drei Schritte: deine Ziele, dein Budget und eine Übersicht. Du bist bei Schritt 1. Mit einem Klick auf einen Schritt springst du dorthin.',
 'Two ways to add goals': 'Zwei Wege, Ziele anzulegen',
 'Describe what you are saving for in your own words and we turn it into goals, or add each goal manually.': 'Beschreibe in eigenen Worten, wofür du sparst, und wir machen daraus Ziele, oder lege jedes Ziel manuell an.',
 'Write a few sentences, for example amounts and rough dates. You can also dictate. Goals we find appear as suggestions that you confirm. Nothing is added without your OK.': 'Schreibe ein paar Sätze, zum Beispiel mit Beträgen und ungefähren Terminen. Du kannst auch diktieren. Gefundene Ziele erscheinen als Vorschläge, die du bestätigst. Ohne dein OK wird nichts hinzugefügt.',
 'A goal in numbers': 'Ein Ziel in Zahlen',
 'Give it a name, an amount and the date you need the money. Add an earliest date if you could need it sooner: a wider window lets us choose better investments.': 'Gib einen Namen, einen Betrag und das Datum an, zu dem du das Geld brauchst. Trage ein frühestes Datum ein, falls du es auch früher brauchen könntest: Ein größerer Zeitraum lässt uns bessere Anlagen wählen.',
 'Liquidity and priority': 'Liquidität und Priorität',
 'Liquidity says how fast you need access: liquid goals stay in call money (a savings account with daily access), locked goals may use fixed deposits and bonds held to maturity, which usually pay more. Priority decides which goal gets money first.': 'Die Liquidität sagt, wie schnell du Zugriff brauchst: Liquide Ziele bleiben auf dem Tagesgeld (ein Sparkonto mit täglichem Zugriff), gebundene Ziele dürfen Festgeld und bis zur Fälligkeit gehaltene Anleihen nutzen, die meist mehr bringen. Die Priorität entscheidet, welches Ziel zuerst Geld bekommt.',
 'What you can save': 'Was du sparen kannst',
 'Enter how much you can put aside each month and how much you already have available now.': 'Gib ein, wie viel du jeden Monat zurücklegen kannst und wie viel du jetzt schon verfügbar hast.',
 'Not sure? Estimate it': 'Unsicher? Lass es schätzen',
 'Upload a bank export (CSV or Excel). We sort your transactions and estimate your free cash flow (income minus fixed and regular costs). You decide how much of it to save. Or try the sample data.': 'Lade einen Kontoauszug (CSV oder Excel) hoch. Wir sortieren deine Umsätze und schätzen deinen freien Cashflow (Einnahmen minus Fixkosten und laufende Kosten). Du entscheidest, wie viel davon du sparst. Oder probiere die Beispieldaten.',
 'Known one-off money in or out, like a bonus or a holiday. The plan takes them into account.': 'Bekannte einmalige Ein- oder Auszahlungen, etwa ein Bonus oder ein Urlaub. Der Plan berücksichtigt sie.',
 'Your starting point': 'Dein Ausgangspunkt',
 'Number of goals, monthly savings and money available now: the inputs of your plan.': 'Anzahl der Ziele, monatliche Sparrate und jetzt verfügbares Geld: die Grundlagen deines Plans.',
 'Can you reach your goals?': 'Erreichst du deine Ziele?',
 'This check counts your savings alone, without interest. Short on a goal? That is where Zinstreppe helps: it puts every euro into deposits, Bunds and ETFs that pay out just in time, so interest can close part of the gap. The investment strategy shows how much.': 'Dieser Check zählt nur deine Ersparnisse, ohne Zinsen. Fehlt bei einem Ziel etwas? Genau da hilft Zinstreppe: Sie legt jeden Euro in Festgeld, Bunds und ETFs an, die rechtzeitig auszahlen, sodass Zinsen einen Teil der Lücke schließen können. Die Anlagestrategie zeigt, wie viel.',
 'Next: the strategy': 'Weiter: die Strategie',
 'When you are happy, open the Investment strategy in the top menu to see where your money goes.': 'Wenn du zufrieden bist, öffne oben im Menü die Anlagestrategie und sieh, wohin dein Geld geht.',
 'This area has several pages: the universe (what we may use), the plan itself, cash flows, interest rate risk and settings.': 'Dieser Bereich hat mehrere Seiten: das Anlageuniversum (was wir nutzen dürfen), den Plan selbst, Zahlungsströme, Zinsänderungsrisiko und Einstellungen.',
 'What may we invest in?': 'Wohin darf angelegt werden?',
 'Choose the asset types: fixed deposits, German government bonds (Bunds) and target-maturity ETFs (funds that hold bonds ending in one year). Offers outside your choice are never proposed.': 'Wähle die Anlagearten: Festgeld, Bundesanleihen (Bunds) und Laufzeit-ETFs (Fonds mit Anleihen, die in einem bestimmten Jahr enden). Angebote außerhalb deiner Auswahl werden nie vorgeschlagen.',
 'Safety and tax': 'Sicherheit und Steuern',
 'Set the minimum credit rating and whether the bank must withhold tax for you automatically. Stricter rules mean fewer offers and often lower rates.': 'Lege das Mindestrating fest und ob die Bank die Steuer automatisch für dich abführen muss. Strengere Regeln bedeuten weniger Angebote und oft niedrigere Zinsen.',
 'Saving recalculates your plan. Then open the Investment plan page.': 'Beim Speichern wird dein Plan neu berechnet. Öffne danach die Seite Anlageplan.',
 'Your plan lives here': 'Dein Plan wohnt hier',
 'Use these tabs to change the universe, check cash flows or test what happens if interest rates move.': 'Mit diesen Reitern änderst du das Universum, prüfst Zahlungsströme oder testest, was bei Zinsänderungen passiert.',
 'The big picture': 'Das große Ganze',
 'How many goals are on track, how many new accounts you would need, the tax you pay and the interest you earn after fees and tax.': 'Wie viele Ziele im Plan sind, wie viele neue Konten nötig wären, welche Steuer du zahlst und wie viele Zinsen du nach Gebühren und Steuern verdienst.',
 'The bond ladder': 'Die Zinstreppe',
 "Each bar is one investment (a rung). It starts when you invest and ends when it matures. Click a bar to see who the issuer is, the rate, the term and where to open the account. The planned rungs in the future use today's rates and can change.": 'Jeder Balken ist eine Anlage (eine Stufe). Er beginnt, wenn du anlegst, und endet bei Fälligkeit. Klicke auf einen Balken, um Emittent, Zins, Laufzeit und das passende Konto zu sehen. Geplante Stufen in der Zukunft nutzen die heutigen Zinsen und können sich ändern.',
 'Same plan as a table': 'Derselbe Plan als Tabelle',
 'Open the table view for every rung with date, product, amount, rate and value at the end. When you have made an investment, click "I did this" so Track goals knows about it.': 'Öffne die Tabellenansicht für jede Stufe mit Datum, Produkt, Betrag, Zins und Wert am Ende. Wenn du eine Anlage getätigt hast, klicke auf „Erledigt“, damit „Ziele verfolgen“ davon weiß.',
 'Where you stand': 'Wo du stehst',
 'Cash you can use now, money already invested and what still needs your confirmation.': 'Geld, das du jetzt nutzen kannst, bereits angelegtes Geld und was noch deine Bestätigung braucht.',
 'Confirm what happened': 'Bestätige, was passiert ist',
 'When a saving date or payout has passed, tell us if it happened. Your plan always starts from what really happened, so it stays accurate.': 'Wenn ein Spartermin oder eine Auszahlung vorbei ist, sag uns, ob sie stattgefunden hat. Dein Plan startet immer vom tatsächlichen Stand und bleibt so genau.',
 'What to do now': 'Was jetzt zu tun ist',
 'The next steps of your plan, e.g. open an account or buy a bond. Do them with your bank or broker, then record them here.': 'Die nächsten Schritte deines Plans, z. B. ein Konto eröffnen oder eine Anleihe kaufen. Erledige sie bei deiner Bank oder deinem Broker und trage sie hier ein.',
 'All investments you hold. Already invested elsewhere? Add them so the plan can use them.': 'Alle Anlagen, die du hältst. Schon woanders angelegt? Trage sie ein, damit der Plan sie berücksichtigen kann.',
 'Show the guided tour for this page': 'Geführte Tour für diese Seite starten',
 'Guided tour for this page': 'Geführte Tour für diese Seite',
 'Replay the welcome tour': 'Willkommenstour wiederholen',
 'Next': 'Weiter',
 'Done': 'Fertig',
 'Skip tour': 'Tour überspringen',
 'Step {n} of {total}': 'Schritt {n} von {total}',
 # --- templates/planner/how_we_rank.html, section 6 (break-even) ---
 '6. Break-even: what call money would have to pay': '6. Break-even: was Tagesgeld zahlen müsste',
 "For every fixed-rate rung, the investment plan shows its <strong>break-even</strong>: the average call-money rate (after fees, before tax, per year) that would leave you with the same amount at the end of the rung. Interest from call money and from these rungs is taxed the same way, so comparing before tax is fair. If call money pays less than this on average over the rung's term, the rung was the better choice.": 'Für jede Stufe mit festem Zins zeigt die Investmentstrategie ihren <strong>Break-even</strong>: den durchschnittlichen Tagesgeldzins (nach Gebühren, vor Steuern, pro Jahr), mit dem du am Ende der Stufe denselben Betrag hättest. Zinsen aus Tagesgeld und aus diesen Stufen werden gleich besteuert, daher ist der Vergleich vor Steuern fair. Zahlt Tagesgeld über die Laufzeit der Stufe im Schnitt weniger, war die Stufe die bessere Wahl.',
 'Nobody knows what call money will pay. As a yardstick, the table shows the <strong>highest average</strong> that floating money earned over any period of 1, 2 or 3 years between %(start)s and %(end)s.': 'Niemand weiß, was Tagesgeld künftig zahlt. Als Maßstab zeigt die Tabelle den <strong>höchsten Durchschnitt</strong>, den variabel angelegtes Geld in einem beliebigen Zeitraum von 1, 2 oder 3 Jahren zwischen %(start)s und %(end)s erzielt hat.',
 'Highest average over any period of': 'Höchster Durchschnitt über einen Zeitraum von',
 '1 year': '1 Jahr',
 '2 years': '2 Jahren',
 '3 years': '3 Jahren',
 "€STR, the ECB's overnight rate": '€STR, der Tagesgeldsatz der EZB',
 '(call money that passes on ECB rates in full)': '(Tagesgeld, das EZB-Zinsen vollständig weitergibt)',
 'from %(d)s': 'ab %(d)s',
 'Average German overnight deposit': 'Durchschnittliche deutsche Sichteinlage',
 '(households, incl. current accounts: a passive saver)': '(private Haushalte, inkl. Girokonten: ein passiver Sparer)',
 "<strong>How to read it:</strong> if a rung's break-even is above a figure, that kind of call money never averaged as much over any period of that length since %(start)s.": '<strong>So liest du die Tabelle:</strong> Liegt der Break-even einer Stufe über einem Wert, hat diese Art von Tagesgeld seit %(start)s in keinem Zeitraum dieser Länge im Schnitt so viel gezahlt.',
 '<strong>Limits.</strong> The past is not a forecast; the period holds one zero-rate phase and one hiking cycle. These are averages, not the best offers: top call-money offers pay more than €STR, but usually only for their guarantee period, and there is no history of them. A higher rate level would also have raised the rates of the rungs. Rates are compounded monthly and annualised, the same basis as the break-even.': '<strong>Grenzen.</strong> Die Vergangenheit ist keine Prognose; der Zeitraum umfasst eine Nullzinsphase und einen Zinserhöhungszyklus. Es sind Durchschnitte, nicht die besten Angebote: Top-Tagesgeldangebote zahlen mehr als der €STR, meist aber nur für ihre Zinsgarantie, und für sie gibt es keine Historie. Ein höheres Zinsniveau hätte auch die Zinsen der Stufen erhöht. Die Durchschnitte sind monatlich aufgezinst und auf ein Jahr umgerechnet, auf derselben Basis wie der Break-even.',
 'Data: €STR monthly averages (ECB Data Portal); MFI interest-rate statistics, overnight deposits of German households (ECB/Deutsche Bundesbank).': 'Daten: €STR-Monatsdurchschnitte (EZB Data Portal); MFI-Zinsstatistik, täglich fällige Einlagen privater Haushalte in Deutschland (EZB/Deutsche Bundesbank).',
 'Bonus rate %(bonus)s %% until %(date)s, then the base rate %(rate)s %% moving with €STR': 'Aktionszins %(bonus)s %% bis %(date)s, danach der Basiszins %(rate)s %%, an den €STR angepasst',
 'Bonus rate %(bonus)s %% until %(date)s, then the base rate %(rate)s %%': 'Aktionszins %(bonus)s %% bis %(date)s, danach der Basiszins %(rate)s %%',
 'Bonus rate %(bonus)s %% until %(date)s, then the typical call-money rate (%(market)s %% today) moving with €STR': 'Aktionszins %(bonus)s %% bis %(date)s, danach der typische Tagesgeldsatz (%(market)s %% heute), an den €STR angepasst',
 'Bonus rate %(bonus)s %% until %(date)s, then the typical call-money rate (%(market)s %% today)': 'Aktionszins %(bonus)s %% bis %(date)s, danach der typische Tagesgeldsatz (%(market)s %% heute)',
 'Bonus rate %(rate)s %% until %(date)s included': 'Aktionszins %(rate)s %% bis %(date)s eingerechnet',
 'Bonus rate %(rate)s %% not included (account you already have, or the bonus has ended)': 'Aktionszins %(rate)s %% nicht eingerechnet (Konto hast du schon, oder die Aktion ist vorbei)',
 'Statutory deposit insurance (Germany) via partner banks': 'Gesetzliche Einlagensicherung (Deutschland) über Partnerbanken',
 'Statutory deposit insurance (Germany) via the partner bank': 'Gesetzliche Einlagensicherung (Deutschland) über die Partnerbank',
 'Statutory deposit insurance (Germany, ING-DiBa)': 'Gesetzliche Einlagensicherung (Deutschland, ING-DiBa)',
 'Statutory deposit insurance (Germany, Commerzbank)': 'Gesetzliche Einlagensicherung (Deutschland, Commerzbank)',
}
