# Pre-computed skepticism analyses for landmark papers (Demo Mode)

EXAMPLES = {
    "lk99": {
        "title": "The First Room-Temperature Ambient-Pressure Superconductor",
        "authors": ["Sukbae Lee", "Ji-Hoon Kim", "Young-Wan Kwon"],
        "published": "2023-07-22",
        "primary_category": "cond-mat.supr-con",
        "pdf_url": "https://arxiv.org/pdf/2307.12008.pdf",
        "arxiv_id": "2307.12008",
        "skepticism_score": 98,
        "status": "Extreme Skepticism",
        "summary": "This paper claimed the discovery of the first room-temperature, ambient-pressure superconductor (LK-99). However, systematic global replication efforts and chemical analyses quickly revealed that the observed phenomena—specifically the sharp drop in electrical resistivity and partial levitation—were not superconductivity. Instead, they were artifacts of copper sulfide (Cu2S) impurities undergoing a structural phase transition, and ferromagnetism from local impurities.",
        "claims_evaluation": [
            {
                "claim": "LK-99 exhibits zero electrical resistivity up to 377 K (104°C) at ambient pressure.",
                "evidence": "Resistivity measurement curves showing a sharp drop to near-zero values at approximately 104°C.",
                "critique": "The sharp resistivity drop occurs at the exact temperature where copper sulfide (Cu2S) impurities undergo a first-order structural phase transition (from hexagonal to monoclinic). In pure LK-99 crystals without Cu2S, the material is actually a highly resistive insulator, proving the drop was an impurity artifact."
            },
            {
                "claim": "LK-99 exhibits magnetic levitation (Meissner Effect) at room temperature.",
                "evidence": "Video and photographic evidence showing a small sample levitating on a permanent magnet.",
                "critique": "The levitation was only partial (one edge remained in contact with the magnet). Independent tests showed this was due to diamagnetism and soft ferromagnetism induced by iron/copper impurities. The sample lacked flux pinning and did not exhibit the Meissner effect (complete exclusion of magnetic fields)."
            },
            {
                "claim": "The crystal structure of LK-99 (modified lead-apatite) is responsible for superconductivity via structural contraction.",
                "evidence": "X-ray diffraction (XRD) data and DFT calculations claiming a one-dimensional conduction path.",
                "critique": "Theoretical calculations assumed an idealized structure. Real synthesized samples contained multi-phase mixtures (Pb9Cu(PO4)6O, Cu2S, and others). The contraction was insufficient to create a superconducting state, and density functional theory (DFT) studies later showed flat bands that favor magnetism or insulation over superconductivity."
            }
        ],
        "pitfalls_detected": [
            {
                "category": "Replicability & Verification",
                "description": "Dozens of high-profile laboratories worldwide (including Max Planck Institute, CSIR India, and Argonne National Lab) synthesized pure LK-99 and found it to be a magnetised insulator with no superconducting properties.",
                "severity": "HIGH",
                "status": "FAIL"
            },
            {
                "category": "Impurity Confounding",
                "description": "The presence of Cu2S impurities was not controlled, and the temperature-dependent phase transition of Cu2S perfectly matches the claimed superconducting transition temperature (104.8°C).",
                "severity": "HIGH",
                "status": "FAIL"
            },
            {
                "category": "Data Quality & Measurement",
                "description": "Electrical contact placement on the heterogeneous material was prone to leaking current, mimicking zero-resistivity state on noisy instrumentation.",
                "severity": "MEDIUM",
                "status": "WARNING"
            },
            {
                "category": "Open Science & Code",
                "description": "Synthesis details were initially vague, and the authors did not share raw material samples or instrument logs with independent verification panels promptly.",
                "severity": "MEDIUM",
                "status": "WARNING"
            }
        ],
        "replication_likelihood": "Extremely Low (<1%)",
        "replication_rationale": "Global consensus has established that LK-99 is not a superconductor. Every feature of the original paper has been explained by conventional solid-state physics of multi-phase material impurities (specifically copper sulfide transitions and iron-apatite ferromagnetism).",
        "actionable_next_steps": [
            "Do not allocate further research, capital, or commercial interest to LK-99 for superconducting applications.",
            "Verify any future room-temperature superconductor claims by requiring immediate SQUID magnetometry data (flux expulsion) and independent synthesis by at least three certified labs before public announcements.",
            "Examine raw materials for first-order structural phase transitions (like Cu2S) when encountering sudden electrical resistance drops in synthesized composites."
        ],
        "suggested_reading": [
            "Max Planck Institute replication study: 'LK-99 is a resistive magnet, not a superconductor'",
            "Nature News editorial: 'How LK-99 was debunked as a superconductor'",
            "University of Maryland Condensed Matter Theory Center: 'Detailed explanation of Cu2S phase transition artifact'"
        ]
    },
    "attention": {
        "title": "Attention Is All You Need",
        "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit", "Llion Jones", "Aidan N. Gomez", "Lukasz Kaiser", "Illia Polosukhin"],
        "published": "2017-06-12",
        "primary_category": "cs.CL",
        "pdf_url": "https://arxiv.org/pdf/1706.03762.pdf",
        "arxiv_id": "1706.03762",
        "skepticism_score": 5,
        "status": "Solid / Highly Reliable",
        "summary": "This seminal paper introduced the Transformer architecture, replacing recurrent and convolutional neural networks with self-attention mechanisms. The paper's methodology is exceptionally sound, code was open-sourced immediately, and the results have been replicated millions of times, forming the basis of modern generative AI.",
        "claims_evaluation": [
            {
                "claim": "Self-attention can replace LSTM/GRU layers for sequence modeling with superior performance and faster training.",
                "evidence": "Empirical results on WMT 2014 English-to-German and English-to-French translation tasks showing state-of-the-art BLEU scores.",
                "critique": "The empirical claims are robustly supported. By eliminating sequential computation, the model parallelizes fully. The BLEU score increases are statistically significant and have been widely replicated and exceeded in subsequent work."
            },
            {
                "claim": "Transformer models generalize well to other tasks like English constituency parsing.",
                "evidence": "Evaluations on the Wall Street Journal corpus showing competitive performance with minimal task-specific tuning.",
                "critique": "Replicated. The multi-head attention mechanism creates representations that excel at structural parsing, showing that the model learns underlying syntax hierarchy without explicit recurrence."
            }
        ],
        "pitfalls_detected": [
            {
                "category": "Computational Resources",
                "description": "Training the larger Transformer model required 8 P100 GPUs for 3.5 days. While common now, it was a high entry barrier at the time, making replication hard for smaller labs.",
                "severity": "LOW",
                "status": "WARNING"
            },
            {
                "category": "Hyperparameter Sensitivity",
                "description": "Transformers are notoriously sensitive to learning rate warm-up schedules and initialization. The paper lists exact parameters, but small deviations can lead to training divergence.",
                "severity": "LOW",
                "status": "WARNING"
            },
            {
                "category": "Replicability & Code",
                "description": "The authors provided the tensor2tensor GitHub repository containing the exact implementation, configuration files, and training scripts, facilitating instant replication.",
                "severity": "NONE",
                "status": "PASS"
            }
        ],
        "replication_likelihood": "100% (Fully Verified)",
        "replication_rationale": "The Transformer is the most replicated and verified machine learning architecture of the decade. The claims are mathematically solid and empirically verified across thousands of model scales and modalities.",
        "actionable_next_steps": [
            "Adopt the Transformer architecture as the baseline for sequence modeling and NLP tasks.",
            "Use warm-up learning rate schedules (like the inverse-square-root schedule in the paper) to ensure stable convergence during training.",
            "Ensure attention weights are analyzed for explainability, noting that attention does not necessarily equate to human-understandable explanation."
        ],
        "suggested_reading": [
            "Harvard NLP's 'The Annotated Transformer' (line-by-line PyTorch walkthrough)",
            "BLEU evaluation pitfalls: 'SacreBLEU: Robust BLEU evaluation for machine translation'"
        ]
    },
    "powerposing": {
        "title": "Power Posing: Brief Nonverbal Displays Affect Neuroendocrine Levels and Risk Tolerance",
        "authors": ["Dana R. Carney", "Amy J.C. Cuddy", "Andy J. Yap"],
        "published": "2010-09-01",
        "primary_category": "Psychological Science (Journal)",
        "pdf_url": "https://pubmed.ncbi.nlm.nih.gov/20855902/",
        "arxiv_id": "Non-arXiv (DOI: 10.1177/0956797610383437)",
        "skepticism_score": 85,
        "status": "High Skepticism",
        "summary": "This highly publicized psychology study claimed that holding high-power poses (expansive body postures) for just two minutes increases testosterone, decreases cortisol, increases risk tolerance, and enhances performance. Subsequent high-powered pre-registered replication studies failed to reproduce the hormonal changes or behavioral effects, and the first author later publicly stated that the effect is not real and was a result of p-hacking.",
        "claims_evaluation": [
            {
                "claim": "High-power posing causes endocrine changes, specifically increasing testosterone and decreasing cortisol.",
                "evidence": "Saliva samples taken before and 17 minutes after posing, showing statistically significant hormonal shifts (p < 0.05).",
                "critique": "Debunked. The sample size was extremely small (N = 42 total, split into two groups). In psychology, such small samples are highly susceptible to false positives. Larger pre-registered replications (N > 300) found exactly zero significant hormonal differences."
            },
            {
                "claim": "Power posing increases risk tolerance and gambling behavior.",
                "evidence": "A gambling task where high-power posing subjects were more likely to take a risky bet (86% vs 60%).",
                "critique": "Failed replication. The behavioral effect was likely a result of demand characteristics (subjects guessing the study's intent) and selective reporting. When tested double-blind, posing had no effect on risk tolerance."
            }
        ],
        "pitfalls_detected": [
            {
                "category": "Sample Size",
                "description": "Extremely small sample size (42 participants, ~21 per condition). Statistical power was insufficient to make reliable claims on highly variable biological markers like hormones.",
                "severity": "HIGH",
                "status": "FAIL"
            },
            {
                "category": "Statistical Methods (p-hacking)",
                "description": "The authors measured many variables and tested multiple outlier removal rules. First author Dana Carney later admitted to selective reporting of variables that crossed the p < 0.05 threshold.",
                "severity": "HIGH",
                "status": "FAIL"
            },
            {
                "category": "Double-Blind Protocol",
                "description": "Experimenters were aware of the hypothesis and posturing conditions of the subjects, introducing unconscious bias into instructions and saliva sample handling.",
                "severity": "MEDIUM",
                "status": "WARNING"
            },
            {
                "category": "Replication Failures",
                "description": "Large-scale replications (e.g., Ranehill et al., 2015 with N=200; and collaborative pre-registered studies) found no physiological or risk-taking effects.",
                "severity": "HIGH",
                "status": "FAIL"
            }
        ],
        "replication_likelihood": "Low (<5%)",
        "replication_rationale": "Multiple rigorous, pre-registered replication attempts with large samples have shown no effect on hormones or risk. The original authors themselves have split, with the lead researcher formally retracting belief in the effect.",
        "actionable_next_steps": [
            "Do not base corporate training, recruitment evaluation, or clinical practices on the physiological claims of power posing.",
            "Treat psychology studies with N < 100 and no pre-registration as exploratory rather than confirmatory.",
            "Look for pre-registered replication studies (like those in the 'Many Labs' project) before adopting behavioral intervention techniques."
        ],
        "suggested_reading": [
            "Dana Carney's formal statement: 'My position on Power Poses'",
            "Ranehill et al. (2015): 'Assessing the Robustness of Power Posing: No Effect on Hormones or Risk Tolerance'",
            "Andrew Gelman's blog: 'The statistical failures of the power posing study'"
        ]
    }
}
