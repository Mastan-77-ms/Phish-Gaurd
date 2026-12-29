import "./RiskReasons.css";
import { evaluateReasons } from "./utils/evaluateReasons";

export default function RiskReasons({ reasons, status }) {
  const { checks } = evaluateReasons(reasons || []);
  const isPhishing = status === "PHISHING";
  const isSuspicious = status === "SUSPICIOUS";
  const isSafe = status === "SAFE";

  const getHeaderIcon = () => {
    if (isPhishing) return "⚠️";
    if (isSuspicious) return "⚡";
    return "✓";
  };

  const getHeaderText = () => {
    if (isPhishing) return "Security Issues Found";
    if (isSuspicious) return "Potential Concerns";
    return "Security Checks Passed";
  };

  return (
    <div className={`risk-reasons-container ${status.toLowerCase()}`}>
      <div className="reasons-header">
        <span className="header-icon">{getHeaderIcon()}</span>
        <span className="header-title">{getHeaderText()}</span>
        <span className="reasons-count">
          {isSafe
            ? '(All Checks Passed)'
            : reasons && reasons.length > 0
              ? `(${reasons.length} ${reasons.length === 1 ? 'Issue' : 'Issues'} Found)`
              : '(All Checks Passed)'}
        </span>
      </div>

      <div className="security-checks">
        {Object.entries(checks).map(([checkId, checkData], index) => (
          <div 
            key={checkId} 
            className={`security-check ${checkData.satisfied ? 'satisfied' : 'unsatisfied'}`}
            style={{ '--delay': `${index * 0.05}s` }}
          >
            <div className="check-header">
              <span className="check-icon">{checkData.details.icon}</span>
              <span className="check-label">{checkData.details.label}</span>
              <span className={`check-status ${checkData.satisfied ? 'pass' : 'fail'}`}>
                {checkData.satisfied ? '✓ PASS' : '✗ FAIL'}
              </span>
            </div>
            
            {checkData.reasons.length > 0 && (
              <div className="check-details">
                <ul className="reasons-list">
                  {checkData.reasons.map((reason, idx) => (
                    <li key={idx} className="reason-detail">
                      <span className="reason-indicator">→</span>
                      <span className="reason-text">{reason}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>

      {isPhishing && (
        <div className="action-recommendation phishing">
          <strong>⛔ Recommendation:</strong> Do not click this link. This URL appears to be a phishing attempt designed to steal your personal information. Multiple security checks have failed.
        </div>
      )}
      {isSuspicious && (
        <div className="action-recommendation suspicious">
          <strong>⚠️ Recommendation:</strong> Be cautious. This URL shows some suspicious characteristics. Verify the sender and website before entering credentials. Some security checks have concerns.
        </div>
      )}
      {isSafe && (
        <div className="action-recommendation safe">
          <strong>✓ Recommendation:</strong> This URL appears safe. All security checks have passed. However, always stay alert and never enter passwords on unexpected pages.
        </div>
      )}
    </div>
  );
}
