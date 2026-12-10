# Diagnostic

* `422` : un champ obligatoire manque ; vérifier les quatre champs du formulaire.
* Réponse sans `CON`/`END` : inspecter le callback et le Content-Type texte.
* `405` : l'URL doit accepter POST, pas seulement GET.
* `403` : vérifier les permissions et une éventuelle liste blanche du fournisseur ; aucune IP n'est inventée ici.
* `+237...` transformé : utiliser `--data-urlencode`.
* Sandbox inaccessible : confirmer que l'URL est HTTPS publiquement joignable, que le canal et le callback sont bien enregistrés, et consulter les logs. Un test local ne prouve pas le sandbox.

