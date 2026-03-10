def calculate_credit_score(financial_analysis, research_results, qualitative_input):
    """
    Calculates final credit score 0-10 based on rules and weights.
    Weights: Financial (40%), Litigation/Reg (25%), Industry (15%), Qualitative (20%).
    """
    
    reason_codes = []
    
    # 1. Financial Health (max 4.0 points)
    fin_score = 4.0
    ratios = financial_analysis.get("ratios", {})
    red_flags = financial_analysis.get("red_flags", [])
    
    # Deductions
    de_ratio = ratios.get("Debt/Equity")
    icr = ratios.get("Interest Coverage Ratio")
    roe = ratios.get("Return on Equity (%)")
    
    if de_ratio and de_ratio > 2.5:
        fin_score -= 1.0
        reason_codes.append("Rejected/Downgraded due to high leverage (D/E > 2.5).")
    elif de_ratio and de_ratio > 1.5:
        fin_score -= 0.5
        reason_codes.append("Moderate leverage concern.")
        
    if icr and icr < 1.0:
        fin_score -= 1.5
        reason_codes.append("Severely weak interest coverage (< 1.0).")
    elif icr and icr < 2.0:
         fin_score -= 0.5
         reason_codes.append("Moderate interest coverage risk.")
         
    if roe is not None:
        if roe > 15.0:
            fin_score += 0.5
            reason_codes.append("Bonus applied for strong Return on Equity (> 15%).")
        elif roe < 5.0:
            fin_score -= 0.5
            reason_codes.append("Penalty for low Return on Equity (< 5%).")
         
    for flag in red_flags:
         fin_score -= 0.5 # Penalty for every explicit red flag (e.g., negative PAT)
         if "Negative Profit" in flag:
             reason_codes.append("Negative PAT decreases score significantly.")
            
    fin_score = max(0.0, min(fin_score, 4.0))

    # 2. Litigation/Regulatory Risk (max 2.5 points)
    # Research Sentiment is 0-10. Let's scale it to 2.5 points max.
    res_score = (research_results.get("sentiment_score", 10) / 10.0) * 2.5
    if res_score < 2.0:
         reason_codes.append(f"Regulatory/Litigation risk detected ({len(research_results.get('risk_flags', []))} flags).")
         
    # 3. Industry Risk (max 1.5 points)
    # Qualitative Input mapping (Low = 1.5, Moderate = 1.0, High = 0.5)
    ind = qualitative_input.get("Industry Risk", "Moderate")
    if ind == "Low": ind_score = 1.5
    elif ind == "Moderate": ind_score = 1.0
    else: 
        ind_score = 0.5
        reason_codes.append("High Industry Risk sector limits score.")
        
    # 4. Qualitative Inputs / Notes (max 2.0 points)
    qual_score = 2.0
    # Dummy simulation: Capacity Utilization
    cap = qualitative_input.get("Capacity Utilization", 80)
    if cap < 50:
         qual_score -= 1.0
         reason_codes.append("Operating at severely low capacity (<50%).")
    elif cap < 65:
         qual_score -= 0.5
    
    promoter_risk = qualitative_input.get("Promoter Risk", "Low")
    if promoter_risk == "High":
         qual_score -= 1.0
         reason_codes.append("High Promoter Risk flagged manually.")
         
    qual_score = max(0.0, min(qual_score, 2.0))

    final_score = fin_score + res_score + ind_score + qual_score
    final_score = round(final_score, 1)

    # Risk Category
    if final_score >= 7.5: risk_category = "Low Risk"
    elif final_score >= 5.0: risk_category = "Moderate Risk"
    else: risk_category = "High Risk"

    # Limit and Spread Recommendations
    rev = qualitative_input.get("Revenue", 0) # Use revenue to base limit
    
    if risk_category == "Low Risk":
          suggested_limit = rev * 0.20 # 20% of revenue
          interest_spread = "MCLR + 1.5% - 2.0%"
    elif risk_category == "Moderate Risk":
          suggested_limit = rev * 0.10 # 10% of revenue
          interest_spread = "MCLR + 3.0% - 4.5%"
    else:
          suggested_limit = 0.0 # Decline
          interest_spread = "N/A (Subject to special approval)"

    return {
        "final_score": final_score,
        "score_components": {
             "Financial Health (max 4)": fin_score,
             "Litigation Risk (max 2.5)": res_score,
             "Industry Risk (max 1.5)": ind_score,
             "Qualitative Input (max 2)": qual_score
        },
        "risk_category": risk_category,
        "suggested_limit": suggested_limit,
        "interest_rate_spread": interest_spread,
        "reason_codes": reason_codes
    }
