// Studio Ansatz: Leistungen, Farben, Sätze. Zeiten und Preise sind erfunden.
(function (g) {
  const X = g.AN = g.AN || {}; if (typeof module !== 'undefined') module.exports = X;
  // Minuten, Preis (schulterlang), Weichheit des Übergangs
  X.L = { glossing: ['Glossing', 60, 65, 1], ansatz: ['Ansatzfarbe', 90, 79, 0], voll: ['Vollfarbe', 120, 115, 0], straehnen: ['Strähnen', 165, 165, .5], balayage: ['Balayage', 195, 210, .85] };
  X.WAS = { glossing: 'Frischt nur den Ton auf. Heller wird es nicht.', ansatz: 'Nur die Zentimeter, die nachgewachsen sind.', voll: 'Eine Farbe vom Ansatz bis in die Spitzen.', straehnen: 'Feine Strähnen in Folie, ab dem Ansatz.', balayage: 'Freihand gemalt, dein Ansatz bleibt naturfarben.' };
  X.LAENGE = { kurz: ['kurz', .85, .9], schulter: ['bis zur Schulter', 1, 1], lang: ['lang', 1.25, 1.2] };
  X.NAT = { 3: 'Schwarzbraun', 4: 'Dunkelbraun', 5: 'Braun', 7: 'Dunkelblond', 8: 'Blond' };
  X.ZIEL = { 4: 'Espresso', 5: 'Kastanie', 6: 'Haselnuss', 7: 'Honig', 8: 'Weizen', 9: 'Stroh', 10: 'Leinen' };
  X.TON = { kuehl: ['kühl', 9], neutral: ['neutral', 14], warm: ['warm', 11] };
  X.HEX = { 3: '#2a1d18', 4: '#3d281d', 5: '#573826', 6: '#7a5233', 7: '#a0713f', 8: '#c39a5e', 9: '#d9bb84', 10: '#ead9b4' };
  X.FRAGEN = [['Tut Blondieren weh?', 'Es kann warm werden und ein bisschen jucken. Wenn es brennt, sag sofort Bescheid. Dann waschen wir aus, egal wie weit die Farbe ist.'], ['Kann ich meine Haarfarbe selbst mitbringen?', 'Nein. Wenn etwas schiefgeht, müssen wir wissen, was drin war.'], ['Ich habe vor zwei Jahren schwarz gefärbt. Ist das noch wichtig?', 'Ja. In den Längen ist die Farbe noch drin, auch wenn man sie nicht mehr sieht. Beim Aufhellen wird sie rot, also sag es uns vorher.'], ['Wie genau ist der Preis?', 'Nach dem Vorgespräch sagen wir ihn dir noch einmal. Mehr als 15 Prozent kommen nicht dazu, und wir fragen dich vorher.'], ['Was, wenn es mir nicht gefällt?', 'Komm in den ersten zwei Wochen noch einmal vorbei. Den Ton korrigieren wir kostenlos.'], ['Muss ich mich unterhalten?', 'Die ersten zehn Minuten schon. Danach kannst du einfach dasitzen.']];
})(typeof window !== 'undefined' ? window : globalThis);
