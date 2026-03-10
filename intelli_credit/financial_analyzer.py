def extract_val(val):
    if isinstance(val, (int, float)):
        return val
    return None

def analyze_financials(financials):
    """
    Calculate financial ratios and detect red flags.
    Returns structured JSON with Analysis.
    """
    analysis = {
        "ratios": {},
        "red_flags": [],
        "strengths": []
    }
    
    rev = extract_val(financials.get("Revenue"))
    pat = extract_val(financials.get("Profit After Tax (PAT)"))
    ebitda = extract_val(financials.get("EBITDA"))
    debt = extract_val(financials.get("Total Debt"))
    equity = extract_val(financials.get("Net Worth"))
    interest = extract_val(financials.get("Interest Expense"))

    # Ratios
    # Return on Equity (ROE)
    if pat is not None and equity and equity > 0:
        roe = (pat / equity) * 100
        analysis["ratios"]["Return on Equity (%)"] = round(roe, 2)
        if roe < 5.0:
            analysis["red_flags"].append(f"Low Return on Equity: {roe:.2f}% (< 5%)")
        elif roe > 15.0:
            analysis["strengths"].append(f"Strong Return on Equity: {roe:.2f}% (> 15%)")

    # 1. Debt to Equity
    if debt is not None and equity and equity > 0:
        de_ratio = debt / equity
        analysis["ratios"]["Debt/Equity"] = round(de_ratio, 2)
        if de_ratio > 2.0:
            analysis["red_flags"].append(f"High Leverage: D/E ratio is {de_ratio:.2f} (> 2.0)")
        elif de_ratio < 1.0:
             analysis["strengths"].append(f"Healthy Leverage: D/E ratio is {de_ratio:.2f}")

    # 2. EBITDA Margin
    if ebitda is not None and rev and rev > 0:
        ebitda_margin = (ebitda / rev) * 100
        analysis["ratios"]["EBITDA Margin (%)"] = round(ebitda_margin, 2)
        if ebitda_margin < 5.0:
            analysis["red_flags"].append(f"Low Operating Margin: {ebitda_margin:.2f}%")

    # 3. Interest Coverage Ratio
    if ebitda is not None and interest and interest > 0:
        icr = ebitda / interest
        analysis["ratios"]["Interest Coverage Ratio"] = round(icr, 2)
        if icr < 1.5:
            analysis["red_flags"].append(f"Weak Interest Coverage: ICR is {icr:.2f} (< 1.5x)")
        elif icr > 3.0:
            analysis["strengths"].append(f"Strong Interest Coverage: ICR is {icr:.2f} (> 3.0x)")

    # 4. Debt to Revenue Ratio
    if debt is not None and rev and rev > 0:
        d2r = debt / rev
        analysis["ratios"]["Debt/Revenue"] = round(d2r, 2)
        if d2r > 1.0:
            analysis["red_flags"].append(f"High Debt to Revenue: {d2r:.2f}x")
        else:
            analysis["strengths"].append(f"Comfortable Debt to Revenue: {d2r:.2f}x")

    # 5. Profit Margin (PAT / Revenue)
    if pat is not None and rev and rev > 0:
        pm = (pat / rev) * 100
        analysis["ratios"]["Profit Margin (%)"] = round(pm, 2)
        if pm < 2.0:
            analysis["red_flags"].append(f"Low Profit Margin: {pm:.2f}%")
        elif pm > 10.0:
            analysis["strengths"].append(f"Strong Profit Margin: {pm:.2f}%")

    # Direct Indicators
    if pat is not None and pat < 0:
        analysis["red_flags"].append(f"Negative Profit After Tax (PAT): ₹ {pat} Cr")
        
    if rev is not None and rev < 10: # Assuming Cr, small scale
        analysis["red_flags"].append(f"Very small scale of operations: Revenue ₹ {rev} Cr")

    if not analysis["ratios"]:
        analysis["ratios"]["Status"] = "Insufficient data for ratio analysis"

    return analysis
