from app.agents_prof.correcteur import agent_correcteur

structured_answers_parfait = {
    "1.1": "Problem Data: Bit Error Rate (BER = 10^-4), Frame size (L = 256 bytes). Question Data: Number of transmitted frames (N = 100), Transmission time (T = 2 s).",
    "1.2": "Find the number of frames containing at least one error among the 100 sent. Calculate the effective throughput. Implicit condition: Errors on each bit are independent.",
    "1.3": "Data: BER = 10^-4, L_bytes = 256. Unknowns: N_err, D_eff.",
    "1.4": "[schema showing data and unknowns]",
    "1.5": "Yes. The frame size must be converted to bits to match the bit error rate. L_bits = 256 x 8 = 2048 bits",
    "2.1": "Yes. Probability of a correct bit: P(bit_ok) = 1 - BER. Probability of a completely correct frame: Pc = (1-BER)^Lbits. Probability of an erroneous frame: Pe = 1 - Pc. Effective throughput formula: Deff = (Correct frames x Lbits) / T",
    "2.2": "Yes. 1. Calculate Pc. 2. Deduce Pe and Nerr. 3. Calculate total useful bits. 4. Divide by T.",
    "3.1": "I will first use the frame size in bits to calculate the probability that no bit is altered. By subtracting from 1, I get the error rate per frame, multiplied by 100.",
    "3.2": "[diagram: frame length in bytes -> bits x8 -> correct frame rate x100 -> answer]",
    "4": "This logic can optimize MTU on noisy wireless networks. If a frame is too large, Pc drops significantly. Applicable to Wi-Fi or satellite links.",
    "5": "Nerr = 100 x 0.1852 = 18.52. Deff = 166871.04 / 2 = 83435.52 bps",
    "6.1": "Yes. Raw throughput would be 102.4 kbps. Effective (83.4 kbps) is lower, logical since we lost 18.5% of packets.",
    "6.2": "Yes.",
    "7.1": "No.",
    "7.2": "Yes. Forcing subtask definition mandates unit verification before numerical application, preventing the 256 vs 2048 error.",
}

corrige_reference = """
Probability of a correct bit: P(bit_ok) = 1 - BER.
Probability of a completely correct frame: Pc = (1-BER)^Lbits.
Probability of an erroneous frame: Pe = 1 - Pc.
Effective throughput formula: Deff = (Correct frames x Lbits) / T.
Important: frame size must be converted from bytes to bits before applying BER.
"""

state = {
    "copy_id": "test-parfait-1",
    "scanned_image_path": "",
    "raw_ocr_text": "",
    "detected_format": "c2pct",
    "format_confidence": 1.0,
    "format_reasoning": "",
    "structured_answers": structured_answers_parfait,
    "reference_correction": corrige_reference,
    "_rag_found": True,
    "phase_scores": None,
    "justifications": None,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

result = agent_correcteur(state)

print("=== Scores par phase (copie PARFAITE) ===\n")
for phase_id, score in result["phase_scores"].items():
    print(f"{phase_id} : {score}/3")
    print(f"  → {result['justifications'][phase_id]}\n")