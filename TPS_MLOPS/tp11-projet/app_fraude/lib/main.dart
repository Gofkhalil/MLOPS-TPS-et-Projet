import 'package:flutter/material.dart';
 
import 'config.dart';
import 'service_fraude.dart';
 
void main() => runApp(const MaterialApp(home: EcranVerification()));
 
class EcranVerification extends StatefulWidget {
  const EcranVerification({super.key});
  @override
  State<EcranVerification> createState() => _EtatEcran();
}
 
class _EtatEcran extends State<EcranVerification> {
  final service = ServiceFraude(urlApi, cleApi); // adresse et cle : lib/config.dart
  final montant = TextEditingController(text: '1800');
  final anciennete = TextEditingController(text: '30');
  final freq24h = TextEditingController(text: '4');
  bool nuit = true;
  bool enCours = false; // etat 2 : chargement
  Prediction? resultat; // etat 3 : resultat
  String? erreur; // etat 4 : erreur
 
  Future<void> verifier() async {
    setState(() {
      enCours = true;
      resultat = null;
      erreur = null;
    });
    try {
      // saisie non numerique -> -1 -> refusee par l'API (422)
      final p = await service.predire({
        'montant': num.tryParse(montant.text) ?? -1,
        'anciennete': int.tryParse(anciennete.text) ?? -1,
        'freq_24h': int.tryParse(freq24h.text) ?? -1,
        'nuit': nuit ? 1 : 0,
      });
      setState(() => resultat = p);
    } on ErreurService catch (e) {
      setState(() => erreur = e.message);
    } finally {
      if (mounted) setState(() => enCours = false);
    }
  }
 
  Widget champ(String libelle, TextEditingController c) => TextField(
    controller: c,
    keyboardType: TextInputType.number,
    decoration: InputDecoration(labelText: libelle),
  );
 
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Controle de fraude')),
    body: ListView(
      padding: const EdgeInsets.all(16),
      children: [
        champ('Montant (MAD)', montant),
        champ('Anciennete du compte (mois)', anciennete),
        champ('Operations sur 24 h', freq24h),
        SwitchListTile(
          title: const Text('Operation de nuit'),
          value: nuit,
          onChanged: (v) => setState(() => nuit = v),
        ),
        FilledButton(
          onPressed: enCours ? null : verifier, // bouton bloque pendant l'appel
          child: enCours
              ? const CircularProgressIndicator()
              : const Text('Verifier'),
        ),
        if (resultat != null)
          Text(
            '${resultat!.fraude ? 'Fraude probable' : 'Transaction normale'} : '
            'probabilite ${resultat!.probabilite}\n'
            'modele ${resultat!.versionModele} - ref. ${resultat!.idRequete}',
          ),
        if (erreur != null)
          Text(erreur!, style: const TextStyle(color: Colors.red)),
      ],
    ),
  );
}
