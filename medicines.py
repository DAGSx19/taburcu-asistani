"""A searchable list of medicine names commonly seen in Turkey.

Names only (generic names in Turkish spelling and some well-known brand names).
The list carries no dose, use or other medical information; it only saves typing
when the user adds a medicine their doctor told them about. Any name that is not
in the list can still be typed in.
"""

_NAMES = """
Allopurinol Alprazolam Amiodaron Amlodipin Amoksisilin Apiksaban Aricept Arcoxia Arveles
Asetilsalisilik asit Atacand Atorvastatin Augmentin Azitromisin Aerius Apranax
Beloc Benexol Bepanthen Bioflor Bisoprolol Budesonid Buscopan
Calpol Cipralex Cipro Clexane Colchicum Dispert Concor Contramal Controloc Coraspin Coumadin
Coversyl Crestor
Dabigatran Dapagliflozin Delix Depakin Deksametazon Deksketoprofen Desloratadin Devit-3
Diamicron Digoksin Diklofenak Diovan Domperidon Donepezil Duphalac Duspatalin
Ebixa Ecopirin Eliquis Empagliflozin Enalapril Enoksaparin Entresto Esomeprazol Essitalopram
Euthyrox
Ferro Sanol Finasterid Flagyl Flukonazol Fluoksetin Folbiol Folik asit Forziga Fucidin Furosemid
Gabapentin Gaviscon Glifor Gliklazid Glimepirid Glucophage
Haloperidol Hidroklorotiyazid Humalog
İbuprofen İnsülin İsosorbid İvabradin
Jardiance Januvia Janumet
Kalsiyum Kandesartan Karbamazepin Keppra Ketiapin Klacid Klaritromisin Klopidogrel Kolşisin
Lacteol Lamictal Lamotrijin Lansoprazol Lansor Lantus Laktuloz Lasix Levemir Levetirasetam
Levodopa Levofloksasin Levotiron Levotiroksin Lipitor Lisinopril Loperamid Losartan Lustral Lyrica
Madopar Magnezyum Majezik Melatonin Memantin Mesalazin Metformin Metilprednizolon Metoklopramid
Metoprolol Metronidazol Micardis Mirtazapin Montelukast Motilium Muscoril
Naproksen Nebivolol Neurontin Nexium Nitrofurantoin Nitrogliserin Norvasc Novalgin NovoRapid Nurofen
Olanzapin Omeprazol Ondansetron
Pantoprazol Pantpas Parasetamol Parol Pedifen Perindopril Pioglitazon Plavix Potasyum Pradaxa
Prednizolon Prednol Pregabalin Prozac
Ramipril Remeron Rennie Risperidon Rivaroksaban Rosuvastatin
Salbutamol Salofalk Seretide Sertralin Setirizin Simetikon Singulair Sitagliptin Siprofloksasin
Spiriva Spironolakton Symbicort
Talcid Tamsulosin Tavanic Tegretol Telmisartan Tiyokolşikosid Tramadol Trimetazidin
Valsartan Vastarel Varfarin Ventolin Voltaren
Xanax Xarelto
Zinnat Zitromax Zolpidem Zyrtec
"""

# Multi-word names are joined above; split on whitespace except for these.
_MULTI = ["Asetilsalisilik asit", "Colchicum Dispert", "Ferro Sanol", "Folik asit"]


def _parse(text: str) -> list[str]:
    for name in _MULTI:
        text = text.replace(name, name.replace(" ", " "))
    names = {w.replace(" ", " ") for w in text.split()}
    names |= {"B12 vitamini", "D vitamini", "Demir"}
    names.discard("Devit-3")
    names.add("Devit-3")
    return sorted(names, key=str.casefold)


MEDICINE_NAMES = _parse(_NAMES)

FORMS = ["Not specified", "Tablet", "Capsule", "Syrup", "Drops", "Inhaler (puffs)", "Injection",
         "Cream / ointment", "Sachet", "Suppository", "Other"]
