from app.agents_prof.extraction_structurelle import agent_extraction_structurelle

# Texte complet reconstruit à partir de l'Example 1 (BER/MTU) que tu as fourni,
# mélangeant énoncé + vraies réponses de l'étudiant modèle
texte_copie = """
Part 1
1.1- Problem Data: Bit Error Rate (BER = 10^-4), Frame size (L = 256 bytes).
Question Data: Number of transmitted frames (N = 100), Transmission time (T = 2 s).

1.2- Find the number of frames containing at least one error among the 100 sent.
Calculate the effective throughput. Implicit condition: Errors on each bit are independent.

1.3- Data: BER = 10^-4, L_bytes = 256. Unknowns: N_err, D_eff.

1.4- [schema showing data and unknowns]

1.5- Yes. The frame size must be converted to bits to match the bit error rate.
L_bits = 256 x 8 = 2048 bits

Part 2
2.1- Yes. Probability of a correct bit: P(bit_ok) = 1 - BER
Probability of a completely correct frame: Pc = (1-BER)^Lbits
Probability of an erroneous frame: Pe = 1 - Pc
Effective throughput formula: Deff = (Correct frames x Lbits) / T

2.2- Yes.
1. Calculate the probability of a correct frame (Pc).
2. Deduce the error probability (Pe) and the number of erroneous frames out of 100.
3. Calculate the total volume of useful bits transmitted.
4. Divide this volume by 2 seconds to get the effective throughput.

Part 3
3.1- I will first use the frame size in bits to calculate the mathematical probability
that no bit is altered during transmission. By subtracting this result from 1, I will get
the error rate per frame, which I will multiply by 100 to answer the first question.
For the second question, I will take the number of intact frames, calculate their weight
in bits, and divide by 2 seconds.

3.2- [diagram: frame length in bytes -> frame length in bits x8 -> correct frame rate x100 -> answer 1; velocity calculation -> answer 2]

Part 4
4- This same mathematical logic can be used to optimize the MTU on a noisy wireless network.
If a frame is too large, Pc drops significantly, and the network spends all its time retransmitting.
This approach can be applied to find the optimal packet size for Wi-Fi or satellite links.

Part 5
5- Number of erroneous frames: Frame size in bits: 256 x 8 = 2048 bits.
Probability of a correct frame: Pc = (1-10^-4)^2048 = 0.8148
Probability of an erroneous frame: Pe = 1 - 0.8148 = 0.1852
Number of erroneous frames out of 100: Nerr = 100 x 0.1852 = 18.52
Effective throughput: Number of correctly received frames: 100 - 18.52 = 81.48 frames.
Total useful bits transmitted: 81.48 x 2048 = 166871.04 bits
Throughput over 2 seconds: Deff = 166871.04 / 2 = 83435.52 bps

Part 6
6.1- Yes. The raw throughput would be (100x2048)/2 = 102.4 kbps. The calculated effective
throughput (83.4 kbps) is lower than the raw throughput, which is perfectly logical since
we lost about 18.5% of the packets in transit.

6.2- Yes.

Part 7
7.1- No.

7.2- Yes. Forcing the definition of subtasks and listing missing data mandates unit
verification before jumping into numerical application, thereby preventing the error
of using 256 as the exponent instead of 2048.
"""

state = {
    "copy_id": "test-c2pct-1",
    "scanned_image_path": "",
    "raw_ocr_text": texte_copie,
    "detected_format": "c2pct",
    "format_confidence": 1.0,
    "format_reasoning": "",
    "structured_answers": None,
    "reference_correction": None,
    "_rag_found": False,
    "phase_scores": None,
    "justifications": None,
    "final_grade": None,
    "needs_human_review": False,
    "professor_validated": False,
    "professor_adjustments": None,
}

result = agent_extraction_structurelle(state)

print("=== Réponses extraites ===\n")
for question, answer in result["structured_answers"].items():
    print(f"[{question}] {answer[:100]}{'...' if len(answer) > 100 else ''}\n")