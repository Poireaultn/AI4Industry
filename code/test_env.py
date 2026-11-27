# Verifie que l'environnement a les versions demandees par AI4Industry
import sys
import torch, tensorflow, ipykernel, pandas, sklearn

attendu = {
    "python": "3.7",
    "torch": "1.12",
    "tensorflow": "2.11.0",
    "ipykernel": "6.16.2",
    "pandas": "1.3.5",
    "sklearn": "1.0.2",
}
obtenu = {
    "python": sys.version.split()[0],
    "torch": torch.__version__,
    "tensorflow": tensorflow.__version__,
    "ipykernel": ipykernel.__version__,
    "pandas": pandas.__version__,
    "sklearn": sklearn.__version__,
}
ok = True
for nom, version in attendu.items():
    bon = obtenu[nom].startswith(version)
    ok = ok and bon
    print(f"{nom:11s} {obtenu[nom]:14s} attendu {version:8s} {'OK' if bon else 'ERREUR'}")

print("calcul torch      :", torch.ones(2, 2).sum().item())
print("calcul tensorflow :", float(tensorflow.reduce_sum(tensorflow.ones((2, 2)))))
print("Tout est bon" if ok else "Il y a une erreur de version")
