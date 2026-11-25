# Raport 6: metoda porównawcza RSS

Analiza 47 rejestracji SVL z 12.11.2026. Przypisanie serii według notatek
użytkownika zapisano w `analysis/prepare_report.py`. Dane z notatek służą
identyfikacji punktów; wartości obliczono z SVL.

```bash
python3 cwiczenia/06-moc-akustyczna-rss/analysis/prepare_report.py
python3 scripts/report.py build 06-moc-akustyczna-rss
```

`data/processed/`: oryginalne podsumowania z SHA256, oktawy dla każdego
punktu, poprawki tła, wyniki JSON i `power-for-report7.csv`.
Parser jest lokalną kopią walidatora z raportu 2, uzupełnioną o odczyt
zbiorczego widma Z. Tolerancja zgodności sumarycznych poziomów i loggera
wynosi 0,021 dB (zaokrąglenia obu zapisów). Surowych SVL nie modyfikowano.
RSS ze świadectwa: Nor278, 2784689. Octave LW przepisano z kolumny oktawowej
strony 2, a nie z szerokopasmowego LWA=93,2 dB. Nie dodawano C2 ze świadectwa
ponownie do już znormalizowanych poziomów. Nie korygowano warunków zajęć
bez danych środowiskowych. Charakterystyki A: standardowe wartości nominalne
na środkach oktaw, wpisane jawnie w skrypcie.

Wyniki A dotyczą wspólnego zakresu 125 Hz–16 kHz. Nie są pełnopasmowym LWA;
pasma niskie mają niedopuszczalny udział tła w części serii.
Nie przypisano pełnej zgodności normowej ani sztucznego budżetu niepewności.
