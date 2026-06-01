from flask import Flask, request, jsonify, render_template
import joblib
import lightgbm as lgb
import pandas as pd
from urllib.parse import urlparse, parse_qs
import re
app = Flask(__name__, template_folder="templates")
model = lgb.Booster(model_file="phishing_lightgbm.txt")
scaler = joblib.load("scaler.pkl")
feature_names = joblib.load("feature_names.pkl")  # training feature names
SENSITIVE_WORDS = {
    "login", "secure", "bank", "account", "update", "confirm", "verify",
    "signin", "password", "billing", "paypal", "ebay", "credential",
    "session", "unlock", "reset", "support", "webscr", "auth", "validation"
}
def is_ip(hostname):
    if not hostname:
        return 0
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", hostname):  # IPv4
        return 1
    if ":" in hostname and re.search(r"[0-9a-fA-F]", hostname):  # IPv6
        return 1
    return 0
def extract_features_from_url(url):
    """Extracts lexical features from a URL string (no HTML crawling)."""
    parsed = urlparse(url if url.startswith(("http://", "https://")) else "http://" + url)
    hostname = parsed.hostname or ""
    path = parsed.path or ""
    query = parsed.query or ""
    scheme = (parsed.scheme or "").lower()
    lower_url = url.lower()
    num_dots = hostname.count('.') + path.count('.')
    subdomain_level = max(0, hostname.count('.') - 1)
    path_level = len([p for p in path.split('/') if p])
    url_length = len(url)
    num_dash = url.count('-')
    num_dash_in_hostname = hostname.count('-')
    at_symbol = 1 if '@' in url else 0
    tilde_symbol = 1 if '~' in url else 0
    num_underscore = url.count('_')
    num_percent = url.count('%')
    num_query_components = len(parse_qs(query))
    num_ampersand = url.count('&')
    num_hash = url.count('#')
    num_numeric_chars = sum(c.isdigit() for c in url)
    no_https = 1 if scheme != 'https' else 0
    ip_address = is_ip(hostname)
    domain_in_paths = 1 if hostname and hostname in path else 0
    https_in_hostname = 1 if "https" in hostname else 0
    hostname_length = len(hostname)
    path_length = len(path)
    query_length = len(query)
    double_slash_in_path = 1 if '//' in path else 0
    features = {}
    suspicious_keywords = [
        "bank", "login", "update", "verify", "account", "secure",
        "confirm", "signin", "password", "billing", "paypal", "ebay"
    ]
    for key in suspicious_keywords:
        features[f"KW_{key}"] = 1 if key in lower_url else 0
    num_sensitive_words = sum(1 for w in SENSITIVE_WORDS if w in lower_url)
    features["HasRU"] = 1 if ".ru" in lower_url else 0
    features["HasCN"] = 1 if ".cn" in lower_url else 0
    features["HasDashInDomain"] = 1 if "-" in hostname else 0
    features["NumSuspiciousKW"] = num_sensitive_words
    features.update({
        'NumDots': num_dots,
        'SubdomainLevel': subdomain_level,
        'PathLevel': path_level,
        'UrlLength': url_length,
        'NumDash': num_dash,
        'NumDashInHostname': num_dash_in_hostname,
        'AtSymbol': at_symbol,
        'TildeSymbol': tilde_symbol,
        'NumUnderscore': num_underscore,
        'NumPercent': num_percent,
        'NumQueryComponents': num_query_components,
        'NumAmpersand': num_ampersand,
        'NumHash': num_hash,
        'NumNumericChars': num_numeric_chars,
        'NoHttps': no_https,
        'IpAddress': ip_address,
        'DomainInPaths': domain_in_paths,
        'HttpsInHostname': https_in_hostname,
        'HostnameLength': hostname_length,
        'PathLength': path_length,
        'QueryLength': query_length,
        'DoubleSlashInPath': double_slash_in_path,
        'NumSensitiveWords': num_sensitive_words,
        # Defaults for HTML-based training features
        'PctExtHyperlinks': 0.0, 'PctExtResourceUrls': 0.0, 'ExtFavicon': 0,
        'InsecureForms': 0, 'RelativeFormAction': 0, 'ExtFormAction': 0,
        'AbnormalFormAction': 0, 'PctNullSelfRedirectHyperlinks': 0.0,
        'FrequentDomainNameMismatch': 0, 'FakeLinkInStatusBar': 0,
        'RightClickDisabled': 0, 'PopUpWindow': 0, 'SubmitInfoToEmail': 0,
        'IframeOrFrame': 0, 'MissingTitle': 0, 'ImagesOnlyInForm': 0,
        'SubdomainLevelRT': 0, 'UrlLengthRT': 0, 'PctExtResourceUrlsRT': 0,
        'AbnormalExtFormActionR': 0, 'ExtMetaScriptLinkRT': 0,
        'PctExtNullSelfRedirectHyperlinksRT': 0
    })

    return features

@app.route('/predict-url', methods=['POST'])
def predict_url():
    data = request.get_json()
    url = data.get("url", "")
    
    if not url:
        return jsonify({"error": "Please send a JSON body with a 'url' field."}), 400
    feats = extract_features_from_url(url)
    df = pd.DataFrame([feats])
    df = df.reindex(columns=feature_names, fill_value=0)

    try:
        scaled = scaler.transform(df)
        if hasattr(model, "predict_proba"):
            prob = model.predict_proba(scaled)[0][1]  # phishing probability
        else:
            raw_score = model.decision_function(scaled)[0]
            prob = 1 / (1 + np.exp(-raw_score))  # sigmoid
        threshold = 0.2
        pred = int(prob >= threshold)

        label = "Phishing ⚠️" if pred == 1 else "Legitimate ✅"

        return jsonify({
            "url": url,
            "prediction": label,
            "confidence": round(prob * 100, 2)  # now always 0–100%
        })

    except Exception as e:
        return jsonify({
            "error": "Prediction failed",
            "detail": str(e)
        }), 500


# python app.py
