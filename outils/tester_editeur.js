// Test automatique de l'éditeur : chaque fichier relu puis réécrit doit être
// identique octet pour octet à l'original (garantie que l'éditeur ne modifie
// jamais le texte de l'histoire tout seul).
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "../editeur/editeur.html"), "utf8");
const code = html.match(/<script id="logique">([\s\S]*?)<\/script>/)[1];
const m = { exports: {} };
new Function("module", code)(m);
const L = m.exports;
const racine = path.join(__dirname, "..");
let ok = 0, erreurs = 0;
for (const dossier of ["cartes", "histoire"]) {
  for (const f of fs.readdirSync(path.join(racine, dossier)).filter(f => f.endsWith(".txt"))) {
    const t = fs.readFileSync(path.join(racine, dossier, f), "utf8");
    let r;
    if (f === "evenements.txt") r = L.ecrireEvenements(L.lireEvenements(t));
    else if (dossier === "histoire") r = L.ecrireHistoire(L.lireHistoire(t));
    else if (t.includes("== grille")) r = L.ecrireCarte(L.lireCarte(t));
    else continue;
    if (r === t) ok++;
    else {
      erreurs++;
      const a = t.split("\n"), b = r.split("\n");
      for (let i = 0; i < Math.max(a.length, b.length); i++)
        if (a[i] !== b[i]) { console.log(`DIFFÉRENCE ${dossier}/${f} ligne ${i + 1}:\n  avant: ${JSON.stringify(a[i])}\n  après: ${JSON.stringify(b[i])}`); break; }
    }
  }
}
// vérification du projet
const projet = { cartes: {}, histoires: {}, evenements: null };
for (const f of fs.readdirSync(path.join(racine, "cartes")).filter(f => f.endsWith(".txt"))) {
  const t = fs.readFileSync(path.join(racine, "cartes", f), "utf8");
  if (f === "evenements.txt") projet.evenements = L.lireEvenements(t);
  else if (t.includes("== grille")) projet.cartes[f.slice(0, -4)] = L.lireCarte(t);
}
for (const f of fs.readdirSync(path.join(racine, "histoire")))
  projet.histoires[f.slice(0, -4)] = L.lireHistoire(fs.readFileSync(path.join(racine, "histoire", f), "utf8"));
const v = L.verifierProjet(projet);
console.log(`Relecture/réécriture identique : ${ok} fichiers OK, ${erreurs} différent(s)`);
console.log("Vérification du projet :");
for (const [t, msg] of v) console.log("  " + (t === "alerte" ? "✗" : t === "ok" ? "✓" : "•") + " " + msg);
process.exit(erreurs ? 1 : 0);
