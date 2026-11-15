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
 'Account menu, %(name)s': 'Kontomenü, %(name)s',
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
 'Goal-based bond ladders for students and young professionals.': 'Zielbasierte Zinstreppen für Studierende und '
                                                                  'Berufseinsteiger.',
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
 'How we rank': 'So bewerten wir',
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
 'happened': 'erfolgt',
 "didn't happen": 'nicht erfolgt',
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
                                                                         '(€STR) erwirtschaften; täglich verkaufbar.',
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
 'Details on How we rank': 'Details unter „So bewerten wir“',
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
 'free money, see cash flows': 'freies Geld, siehe Zahlungsströme',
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
 'Cash flows': 'Zahlungsströme',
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
 'after fees and tax, on €%(x)s set aside for your goals': 'nach Gebühren und Steuern, auf €%(x)s für deine Ziele'}
