import re

def extract_keywords(text):
    """
    Scans the text for specific positive and negative keywords.
    """
    positive_kw_map = {
        "expansion": "Company Announces Expansion Plans",
        "strong growth": "Company Reports Strong Revenue Growth",
        "profit surge": "Record Profit Surge Observed",
        "capacity expansion": "New Capacity Expansion Driving Growth",
        "new contracts": "Major New Contracts Secured",
        "merger": "Potential Merger or Acquisition Explored",
        "partnership": "Strategic Partnership Secured",
        "upgrade": "Rating Agency Upgrades Outlook"
    }
    
    negative_kw_map = {
        "litigation": "Company Faces Ongoing Legal Dispute",
        "default": "Concerns Over Debt Default",
        "slowdown": "Industry Headwinds Impact Margins",
        "fraud": "Allegations of Financial Fraud Surfaced",
        "npa": "Rising NPA Levels Raise Red Flags",
        "restructuring": "Debt Restructuring Talks Initiated",
        "bankruptcy": "Bankruptcy Proceedings Initiated",
        "investigation": "Regulatory Investigation Underway",
        "downgrade": "Rating Agency Downgrades Outlook",
        "penalty": "Regulatory Penalty Imposed"
    }

    text_lower = text.lower()
    
    pos_detected = []
    neg_detected = []
    headlines = set()

    # Find positive signals
    for kw, headline in positive_kw_map.items():
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            pos_detected.append(kw)
            headlines.add(headline)

    # Find negative signals
    for kw, headline in negative_kw_map.items():
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            neg_detected.append(kw)
            headlines.add(headline)

    return pos_detected, neg_detected, list(headlines)

def calculate_dynamic_sentiment(pos_count, neg_count):
    """
    Calculates a dynamic sentiment score between 1 and 10.
    Starts at a base score of 5.0. 
    Adds points for positive keywords, subtracts for negative.
    """
    base_score = 5.0
    pos_impact = pos_count * 1.5
    neg_impact = neg_count * 2.0
    
    final_score = base_score + pos_impact - neg_impact
    final_score = max(1.0, min(10.0, final_score))
    
    breakdown = {
        "Base Score": base_score,
        "Positive Impact": f"+{pos_impact}",
        "Negative Impact": f"-{neg_impact}",
        "Final Score": float(round(final_score, 1))
    }
    
    return float(round(final_score, 1)), breakdown

def conduct_research(company_name, promoter_name, text_data="", qual_notes=""):
    """
    Analyzes company, promoter, extracted document text, and qualitative notes
    to generate dynamic sentiment, simulated headlines, and explainable risk metrics.
    """
    if text_data is None: text_data = ""
    if qual_notes is None: qual_notes = ""
        
    # Combine inputs into a single corpus for scanning
    combined_corpus = f"{company_name} {promoter_name} {text_data} {qual_notes}"
    
    # Extract keywords
    pos_signals, neg_signals, headlines = extract_keywords(combined_corpus)
    
    # Generate headlines fallbacks
    if not headlines:
        headlines.append("Neutral Sector Outlook Observed")
        
    # Calculate score
    sentiment_score, breakdown = calculate_dynamic_sentiment(len(pos_signals), len(neg_signals))
    
    # Format negative signals as risk flags to maintain interface compatibility
    risk_flags = [f"Detected Risk: {kw.title()}" for kw in neg_signals]
    
    return {
        "headlines": headlines,
        "risk_flags": risk_flags,
        "sentiment_score": sentiment_score,
        "positive_signals": pos_signals,
        "negative_signals": neg_signals,
        "calculation_breakdown": breakdown
    }
