window.MOUSE_DATA = {
 "company": {
  "name": "Acme Industrie SAS",
  "note": "fictitious company",
  "fy": "1 Sept 2026 – 31 Aug 2027",
  "siren": "530000001"
 },
 "rules": "2027.01-v0.1",
 "volumes": {
  "einvoices": 2609,
  "fec_lines": 14618,
  "returns": 12,
  "payments": 281,
  "international": 123,
  "suppliers": 120
 },
 "coverage": {
  "2026-09": 5698.43,
  "2026-10": 4746.21,
  "2026-11": 11482.02,
  "2026-12": 9136.89,
  "2027-01": 13582.49,
  "2027-02": 3050.61,
  "2027-03": 7565.64,
  "2027-04": 9416.6,
  "2027-05": 11509.71,
  "2027-06": 13455.71,
  "2027-07": 10824.68,
  "2027-08": 11792.43
 },
 "findings": [
  {
   "id": "G01",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2026-09",
   "gap": -84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "values": {
    "Flows (mirror)": 246571.44,
    "Filed return (CA3)": 162571.44,
    "Books (FEC)": 162571.44
   },
   "docs": []
  },
  {
   "id": "G02",
   "test": "T05",
   "check": "EU purchase of goods not self-assessed",
   "client_label": "EU purchase with no self-assessed VAT",
   "period": "2026-09",
   "gap": 84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "docs": [
    {
     "doc": "FA2601152",
     "what": "net 420,000 € from DE375314443"
    }
   ]
  },
  {
   "id": "G03",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2026-10",
   "gap": 9350.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A08",
   "anomaly_label": "Purchase entry with VAT deducted, supplier covered by e-invoicing, no electronic invoice",
   "values": {
    "Flows (mirror)": 185495.58,
    "Filed return (CA3)": 194845.58,
    "Books (FEC)": 194845.58
   },
   "docs": []
  },
  {
   "id": "G04",
   "test": "T04",
   "check": "Purchase entry with VAT deducted, no e-invoice (covered supplier)",
   "client_label": "VAT deducted with no e-invoice from a covered supplier",
   "period": "2026-10",
   "gap": 2550.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 271 II (deduction requires holding an invoice)",
   "anomaly": "A08",
   "anomaly_label": "Purchase entry with VAT deducted, supplier covered by e-invoicing, no electronic invoice",
   "docs": [
    {
     "doc": "FA2601151",
     "entry": "AC001148",
     "what": "supplier SIREN 654750769 issues e-invoices"
    }
   ]
  },
  {
   "id": "G05",
   "test": "T01",
   "check": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Output VAT: filed return ≠ mirror return",
   "period": "2026-11",
   "gap": -1829.62,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 (chargeability) and 287 (return)",
   "anomaly": "A01",
   "anomaly_label": "Sales invoice (goods) missing from the CA3",
   "values": {
    "Flows (mirror)": 485662.44,
    "Filed return (CA3)": 483832.82,
    "Books (FEC)": 485662.44
   },
   "docs": []
  },
  {
   "id": "G06",
   "test": "T01",
   "check": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Output VAT: filed return ≠ mirror return",
   "period": "2026-12",
   "gap": 915.65,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 (chargeability) and 287 (return)",
   "anomaly": "A02",
   "anomaly_label": "Credit note issued but not taken into account on the CA3 (output VAT over-declared)",
   "values": {
    "Flows (mirror)": 480534.9,
    "Filed return (CA3)": 481450.55,
    "Books (FEC)": 480534.9
   },
   "docs": []
  },
  {
   "id": "G07",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2026-12",
   "gap": -90800.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "values": {
    "Flows (mirror)": 285010.78,
    "Filed return (CA3)": 194210.78,
    "Books (FEC)": 194210.78
   },
   "docs": []
  },
  {
   "id": "G08",
   "test": "T05",
   "check": "EU purchase of goods not self-assessed",
   "client_label": "EU purchase with no self-assessed VAT",
   "period": "2026-12",
   "gap": 84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "docs": [
    {
     "doc": "FA2601153",
     "what": "net 420,000 € from DE375314443"
    }
   ]
  },
  {
   "id": "G09",
   "test": "T08",
   "check": "VAT deducted on an excluded expense",
   "client_label": "VAT deducted on an expense of an excluded type",
   "period": "2026-12",
   "gap": 1250.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI ann. II art. 206 IV-2 (exclusions from the right to deduct)",
   "anomaly": "A14",
   "anomaly_label": "VAT deducted on client gifts (per-recipient threshold to be checked)",
   "docs": [
    {
     "doc": "FA2601158",
     "what": "expense type: cadeaux"
    }
   ]
  },
  {
   "id": "G10",
   "test": "T01",
   "check": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Output VAT: filed return ≠ mirror return",
   "period": "2027-01",
   "gap": -4300.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 (chargeability) and 287 (return)",
   "anomaly": "A03",
   "anomaly_label": "Invoice issued in the flow, missing from the FEC and the CA3",
   "values": {
    "Flows (mirror)": 435919.3,
    "Filed return (CA3)": 431619.3,
    "Books (FEC)": 431619.3
   },
   "docs": [
    {
     "doc": "FV2701711",
     "what": "in the flows, not in the books"
    }
   ]
  },
  {
   "id": "G11",
   "test": "T03",
   "check": "E-invoice with no accounting entry",
   "client_label": "E-invoice received or issued, not in the books",
   "period": "2027-01",
   "gap": 4300.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 289 (invoicing) and 271 (deduction)",
   "anomaly": "A03",
   "anomaly_label": "Invoice issued in the flow, missing from the FEC and the CA3",
   "docs": [
    {
     "doc": "FV2701711",
     "what": "issued invoice, no entry in the FEC"
    }
   ]
  },
  {
   "id": "G12",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-02",
   "gap": 182000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A04",
   "anomaly_label": "Deductible VAT for February 2027: CA3 higher than the FEC by €182,000 (deduction without a supporting document)",
   "values": {
    "Flows (mirror)": 189976.92,
    "Filed return (CA3)": 371976.92,
    "Books (FEC)": 189976.92
   },
   "docs": []
  },
  {
   "id": "G13",
   "test": "T08",
   "check": "VAT deducted on an excluded expense",
   "client_label": "VAT deducted on an expense of an excluded type",
   "period": "2027-02",
   "gap": 840.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI ann. II art. 206 IV-2 (exclusions from the right to deduct)",
   "anomaly": "A13",
   "anomaly_label": "VAT deducted on staff accommodation",
   "docs": [
    {
     "doc": "FA2701157",
     "what": "expense type: logement"
    }
   ]
  },
  {
   "id": "G14",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-03",
   "gap": -82120.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A05",
   "anomaly_label": "Credit note received in the flow, neither booked nor adjusted",
   "values": {
    "Flows (mirror)": 276006.98,
    "Filed return (CA3)": 193886.98,
    "Books (FEC)": 193886.98
   },
   "docs": [
    {
     "doc": "FA2701148",
     "what": "in the flows, not in the books"
    }
   ]
  },
  {
   "id": "G15",
   "test": "T03",
   "check": "E-invoice with no accounting entry",
   "client_label": "E-invoice received or issued, not in the books",
   "period": "2027-03",
   "gap": -1880.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 289 (invoicing) and 271 (deduction)",
   "anomaly": "A05",
   "anomaly_label": "Credit note received in the flow, neither booked nor adjusted",
   "docs": [
    {
     "doc": "FA2701148",
     "what": "received credit note, no entry in the FEC"
    }
   ]
  },
  {
   "id": "G16",
   "test": "T05",
   "check": "EU purchase of goods not self-assessed",
   "client_label": "EU purchase with no self-assessed VAT",
   "period": "2027-03",
   "gap": 84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "docs": [
    {
     "doc": "FA2701154",
     "what": "net 420,000 € from DE375314443"
    }
   ]
  },
  {
   "id": "G17",
   "test": "T07",
   "check": "Exempt EU supply to an invalid VAT number",
   "client_label": "Exempt EU sale to a VAT number marked invalid in VIES",
   "period": "2027-03",
   "gap": 18304.9,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 262 ter I (exemption of intra-EU supplies)",
   "anomaly": "A12",
   "anomaly_label": "Exempt intra-EU supplies to a VAT number that is invalid in VIES",
   "docs": [
    {
     "doc": "FV2701712",
     "what": "exempt net 18,305 € to PL0000000000 (invalid in VIES)"
    }
   ]
  },
  {
   "id": "G18",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-04",
   "gap": -2960.22,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A06",
   "anomaly_label": "Invoice received in the flow with no purchase entry (deduction missed)",
   "values": {
    "Flows (mirror)": 246296.73,
    "Filed return (CA3)": 243336.51,
    "Books (FEC)": 243336.51
   },
   "docs": [
    {
     "doc": "FA2701149",
     "what": "in the flows, not in the books"
    }
   ]
  },
  {
   "id": "G19",
   "test": "T03",
   "check": "E-invoice with no accounting entry",
   "client_label": "E-invoice received or issued, not in the books",
   "period": "2027-04",
   "gap": 2960.22,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 289 (invoicing) and 271 (deduction)",
   "anomaly": "A06",
   "anomaly_label": "Invoice received in the flow with no purchase entry (deduction missed)",
   "docs": [
    {
     "doc": "FA2701149",
     "what": "received invoice, no entry in the FEC"
    }
   ]
  },
  {
   "id": "G20",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-05",
   "gap": -2696.61,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A07",
   "anomaly_label": "Invoice received in the flow with no purchase entry (deduction missed)",
   "values": {
    "Flows (mirror)": 231843.16,
    "Filed return (CA3)": 229146.55,
    "Books (FEC)": 229146.55
   },
   "docs": [
    {
     "doc": "FA2701150",
     "what": "in the flows, not in the books"
    }
   ]
  },
  {
   "id": "G21",
   "test": "T03",
   "check": "E-invoice with no accounting entry",
   "client_label": "E-invoice received or issued, not in the books",
   "period": "2027-05",
   "gap": 2696.61,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 289 (invoicing) and 271 (deduction)",
   "anomaly": "A07",
   "anomaly_label": "Invoice received in the flow with no purchase entry (deduction missed)",
   "docs": [
    {
     "doc": "FA2701150",
     "what": "received invoice, no entry in the FEC"
    }
   ]
  },
  {
   "id": "G22",
   "test": "T07",
   "check": "Exempt EU supply to an invalid VAT number",
   "client_label": "Exempt EU sale to a VAT number marked invalid in VIES",
   "period": "2027-05",
   "gap": 14251.93,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 262 ter I (exemption of intra-EU supplies)",
   "anomaly": "A12",
   "anomaly_label": "Exempt intra-EU supplies to a VAT number that is invalid in VIES",
   "docs": [
    {
     "doc": "FV2701714",
     "what": "exempt net 14,252 € to PL0000000000 (invalid in VIES)"
    }
   ]
  },
  {
   "id": "G23",
   "test": "T01",
   "check": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Output VAT: filed return ≠ mirror return",
   "period": "2027-06",
   "gap": -150026.36,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 (chargeability) and 287 (return)",
   "anomaly": "A10",
   "anomaly_label": "40 output VAT entries for June 2027 posted after the CA3 was filed, not adjusted",
   "values": {
    "Flows (mirror)": 522175.56,
    "Filed return (CA3)": 372149.2,
    "Books (FEC)": 522175.56
   },
   "docs": [
    {
     "doc": "FV2700318",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700109",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700181",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700236",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700385",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700744",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700739",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700437",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700675",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700688",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700977",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700284",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700332",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700479",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2701021",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700375",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700523",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700778",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700095",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700149",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700321",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700349",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700408",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2701097",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700950",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700185",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700903",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700466",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700791",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700216",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700625",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700836",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700987",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2701192",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700252",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700530",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700909",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700459",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2701125",
     "what": "booked after the return was filed"
    },
    {
     "doc": "FV2700070",
     "what": "booked after the return was filed"
    }
   ]
  },
  {
   "id": "G24",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-06",
   "gap": -84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "values": {
    "Flows (mirror)": 301427.55,
    "Filed return (CA3)": 217427.55,
    "Books (FEC)": 217427.55
   },
   "docs": []
  },
  {
   "id": "G25",
   "test": "T05",
   "check": "EU purchase of goods not self-assessed",
   "client_label": "EU purchase with no self-assessed VAT",
   "period": "2027-06",
   "gap": 84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "docs": [
    {
     "doc": "FA2701155",
     "what": "net 420,000 € from DE375314443"
    }
   ]
  },
  {
   "id": "G26",
   "test": "T06",
   "check": "VAT entries validated after the return was filed",
   "client_label": "VAT entries booked after the return was filed",
   "period": "2027-06",
   "gap": 150026.36,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts)",
   "anomaly": "A10",
   "anomaly_label": "40 output VAT entries for June 2027 posted after the CA3 was filed, not adjusted",
   "docs": [
    {
     "doc": "FV2700318",
     "entry": "VT000318",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700109",
     "entry": "VT000109",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700181",
     "entry": "VT000181",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700236",
     "entry": "VT000236",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700385",
     "entry": "VT000385",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700744",
     "entry": "VT000744",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700739",
     "entry": "VT000739",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700437",
     "entry": "VT000437",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700675",
     "entry": "VT000675",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700688",
     "entry": "VT000688",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700977",
     "entry": "VT000977",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700284",
     "entry": "VT000284",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700332",
     "entry": "VT000332",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700479",
     "entry": "VT000479",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2701021",
     "entry": "VT001021",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700375",
     "entry": "VT000375",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700523",
     "entry": "VT000523",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700778",
     "entry": "VT000778",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700095",
     "entry": "VT000095",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700149",
     "entry": "VT000149",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700321",
     "entry": "VT000321",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700349",
     "entry": "VT000349",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700408",
     "entry": "VT000408",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2701097",
     "entry": "VT001097",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700950",
     "entry": "VT000950",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700185",
     "entry": "VT000185",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700903",
     "entry": "VT000903",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700466",
     "entry": "VT000466",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700791",
     "entry": "VT000791",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700216",
     "entry": "VT000216",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700625",
     "entry": "VT000625",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700836",
     "entry": "VT000836",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700987",
     "entry": "VT000987",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2701192",
     "entry": "VT001192",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700252",
     "entry": "VT000252",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700530",
     "entry": "VT000530",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700909",
     "entry": "VT000909",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700459",
     "entry": "VT000459",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2701125",
     "entry": "VT001125",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    },
    {
     "doc": "FV2700070",
     "entry": "VT000070",
     "what": "validated 2027-08-04, return filed 2027-07-20"
    }
   ]
  },
  {
   "id": "G27",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-07",
   "gap": -2517.07,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A11",
   "anomaly_label": "Purchase entry for July 2027 posted after the CA3 was filed, VAT never deducted",
   "values": {
    "Flows (mirror)": 195468.36,
    "Filed return (CA3)": 192951.29,
    "Books (FEC)": 195468.36
   },
   "docs": [
    {
     "doc": "FA2700699",
     "what": "booked after the return was filed"
    }
   ]
  },
  {
   "id": "G28",
   "test": "T06",
   "check": "VAT entries validated after the return was filed",
   "client_label": "VAT entries booked after the return was filed",
   "period": "2027-07",
   "gap": 2517.07,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts)",
   "anomaly": "A11",
   "anomaly_label": "Purchase entry for July 2027 posted after the CA3 was filed, VAT never deducted",
   "docs": [
    {
     "doc": "FA2700699",
     "entry": "AC000699",
     "what": "validated 2027-08-26, return filed 2027-08-20"
    }
   ]
  },
  {
   "id": "G29",
   "test": "T02",
   "check": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "client_label": "Deductible VAT: filed return ≠ mirror return",
   "period": "2027-08",
   "gap": -84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "values": {
    "Flows (mirror)": 265295.64,
    "Filed return (CA3)": 181295.64,
    "Books (FEC)": 181295.64
   },
   "docs": []
  },
  {
   "id": "G30",
   "test": "T05",
   "check": "EU purchase of goods not self-assessed",
   "client_label": "EU purchase with no self-assessed VAT",
   "period": "2027-08",
   "gap": 84000.0,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4",
   "anomaly": "A09",
   "anomaly_label": "Intra-EU acquisitions (€2.1M excl. VAT) not self-assessed",
   "docs": [
    {
     "doc": "FA2701156",
     "what": "net 420,000 € from DE375314443"
    }
   ]
  },
  {
   "id": "G31",
   "test": "T07",
   "check": "Exempt EU supply to an invalid VAT number",
   "client_label": "Exempt EU sale to a VAT number marked invalid in VIES",
   "period": "2027-08",
   "gap": 11308.21,
   "rules": "2027.01-v0.1",
   "basis": "CGI art. 262 ter I (exemption of intra-EU supplies)",
   "anomaly": "A12",
   "anomaly_label": "Exempt intra-EU supplies to a VAT number that is invalid in VIES",
   "docs": [
    {
     "doc": "FV2701713",
     "what": "exempt net 11,308 € to PL0000000000 (invalid in VIES)"
    }
   ]
  }
 ],
 "tests": [
  {
   "id": "T01",
   "name": "Mirror return · output VAT (flows ↔ CA3 ↔ FEC)",
   "basis": "CGI art. 269 (chargeability) and 287 (return)"
  },
  {
   "id": "T02",
   "name": "Mirror return · deductible VAT (flows ↔ CA3 ↔ FEC)",
   "basis": "CGI art. 269 and 271 (repayment if the CA3 exceeds the mirror); ann. II art. 208 (if a deduction was omitted)"
  },
  {
   "id": "T03",
   "name": "E-invoice with no accounting entry",
   "basis": "CGI art. 289 (invoicing) and 271 (deduction)"
  },
  {
   "id": "T04",
   "name": "Purchase entry with VAT deducted, no e-invoice (covered supplier)",
   "basis": "CGI art. 271 II (deduction requires holding an invoice)"
  },
  {
   "id": "T05",
   "name": "EU purchase of goods not self-assessed",
   "basis": "CGI art. 256 bis (intra-EU acquisitions); fine CGI art. 1788 A-4"
  },
  {
   "id": "T06",
   "name": "VAT entries validated after the return was filed",
   "basis": "CGI art. 287; C. com. art. L.123-12 et seq. (evidential value of the accounts)"
  },
  {
   "id": "T07",
   "name": "Exempt EU supply to an invalid VAT number",
   "basis": "CGI art. 262 ter I (exemption of intra-EU supplies)"
  },
  {
   "id": "T08",
   "name": "VAT deducted on an excluded expense",
   "basis": "CGI ann. II art. 206 IV-2 (exclusions from the right to deduct)"
  },
  {
   "id": "T09",
   "name": "Same invoice deducted twice",
   "basis": "CGI art. 271 (one deduction per invoice)"
  },
  {
   "id": "T10",
   "name": "Credit note received, deduction not reversed",
   "basis": "CGI art. 271; Directive 2006/112/EC art. 185 (adjustment of the deduction when a credit note is received)"
  },
  {
   "id": "T11",
   "name": "EU service not self-assessed",
   "basis": "CGI art. 259 and 283-2 (B2B services from a non-established supplier); fine CGI art. 1788 A-4"
  }
 ],
 "plan": {
  "repay": 182000,
  "not_self_assessed": 2100000,
  "fine": 21000,
  "recover": 9090
 },
 "law_to_test": {
  "text": "CGI art. 269-2 d",
  "topic": "when VAT on intra-EU acquisitions of goods becomes due",
  "time": "2 min 12 s",
  "cases": 12,
  "found": -7700,
  "code": "def fifteenth_of_next_month(d):\n    \"\"\"15th of the month after date d.\"\"\"\n    if d.month == 12:\n        return date(d.year + 1, 1, 15)\n    return date(d.year, d.month + 1, 15)\n\n\ndef aic_vat_due_date(delivery, invoice, delivery_floor=True):\n    \"\"\"CGI art. 269-2 d: VAT on an intra-EU acquisition is due\n    on the 15th of the month after delivery, or on the\n    invoice date if the invoice comes earlier.\"\"\"\n    limit = fifteenth_of_next_month(delivery)\n    if invoice is None or invoice >= limit:\n        return limit\n    if delivery_floor and invoice < delivery:\n        return delivery   # uncertainty no. 1: flagged for the lawyer\n    return invoice"
 }
};
