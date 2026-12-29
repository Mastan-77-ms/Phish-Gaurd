// Shared helper to evaluate risk reasons into consistent checks and feature objects
export function evaluateReasons(reasons = []) {
  const allSecurityChecks = [
    { id: "https", label: "HTTPS/SSL Encryption", icon: "🔒" },
    { id: "tld", label: "Legitimate Top-Level Domain", icon: "🌐" },
    { id: "subdomain", label: "Valid Subdomain Structure", icon: "🔗" },
    { id: "keywords", label: "No Phishing Keywords", icon: "🔍" },
    { id: "characters", label: "No Unsafe Characters", icon: "⚠️" },
    { id: "ip", label: "Uses Domain Name (Not IP)", icon: "📍" },
    { id: "length", label: "Normal URL Length", icon: "📏" }
  ];

  const checks = {};
  allSecurityChecks.forEach(check => {
    checks[check.id] = { satisfied: true, reasons: [], details: check };
  });

  if (reasons && reasons.length > 0) {
    reasons.forEach(reason => {
      const reasonLower = reason ? reason.toLowerCase() : "";
      const isPositive = reason && reason.includes("[+]");
      const isNegative = reason && (reason.includes("→") || reason.includes("🚫") || reasonLower.includes("[high risk]") || reasonLower.includes("[warn]") || reasonLower.includes("critical"));

      if (reasonLower.includes("hostname") && (reasonLower.includes("invalid delimiters") || reasonLower.includes("comma") || reasonLower.includes("semicolon"))) {
        checks["subdomain"].satisfied = false;
        checks["characters"].satisfied = false;
        checks["ip"].satisfied = false;
        checks["subdomain"].reasons.push(reason);
      } else if (reasonLower.includes("protocol")) {
        if (reasonLower.includes("invalid") || reasonLower.includes("no protocol")) {
          checks["https"].satisfied = false;
          checks["https"].reasons.push(reason);
        } else if (reasonLower.includes("'http'") && reasonLower.includes("instead") && reasonLower.includes("https")) {
          checks["https"].satisfied = false;
          checks["https"].reasons.push(reason);
        } else {
          checks["https"].satisfied = isPositive ? true : !isNegative;
          checks["https"].reasons.push(reason);
        }
      } else if (reasonLower.includes("tld") || reasonLower.includes("top level domain") || reasonLower.includes("top-level domain")) {
        checks["tld"].satisfied = isPositive ? true : !isNegative;
        checks["tld"].reasons.push(reason);
      } else if (reasonLower.includes("subdomain")) {
        checks["subdomain"].satisfied = isPositive ? true : !isNegative;
        checks["subdomain"].reasons.push(reason);
      } else if (reasonLower.includes("keyword")) {
        checks["keywords"].satisfied = isPositive ? true : !isNegative;
        checks["keywords"].reasons.push(reason);
      } else if (reasonLower.includes("character") || reasonLower.includes("unsafe")) {
        checks["characters"].satisfied = isPositive ? true : !isNegative;
        checks["characters"].reasons.push(reason);
      } else if (reasonLower.includes("ip") || reasonLower.includes("domain name")) {
        const isCriticalIPFailure = reasonLower.includes("critical") && reasonLower.includes("ip address");
        checks["ip"].satisfied = isPositive ? true : (isCriticalIPFailure ? false : !isNegative);
        checks["ip"].reasons.push(reason);
      } else if (reasonLower.includes("length")) {
        checks["length"].satisfied = isPositive ? true : !isNegative;
        checks["length"].reasons.push(reason);
      }
    });
  }

  // Build features object matching FeatureAnalysis expectations
  const features = {};
  let total_feature_risk = 0;
  Object.entries(checks).forEach(([k, v]) => {
    const safe = !!v.satisfied;
    const risk_score = safe ? 0 : 15;
    features[k === 'https' ? 'https_ssl_encryption' : k === 'tld' ? 'legitimate_tld' : k === 'keywords' ? 'no_phishing_keywords' : k === 'characters' ? 'no_unsafe_characters' : k === 'ip' ? 'uses_domain_name' : k === 'length' ? 'normal_url_length' : k] = {
      safe: safe,
      icon: v.details.icon,
      value: safe ? 'PASS' : 'FAIL',
      risk_score: risk_score
    };
    total_feature_risk += risk_score;
  });

  features.total_feature_risk = total_feature_risk;

  return { checks, features };
}
