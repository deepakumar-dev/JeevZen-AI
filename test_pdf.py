
from utils.pdf_generator import generate_pdf_report

# English test
english_report = """
# Security Analysis
Risk Score: 85/100
Risk Level: HIGH

## Warning Signs
- Suspicious payment request.
- Request for personal banking details.
- Urgent action demanded.

## Recommended Actions
- Do not share OTPs.
- Do not transfer money.
- Verify through official channels.
"""

# Tamil test
tamil_report = """
# பாதுகாப்பு ஆய்வு
ஆபத்து நிலை: அதிகம்

## எச்சரிக்கை அறிகுறிகள்
- சந்தேகத்திற்குரிய பணம் செலுத்தும் கோரிக்கை.
- வங்கி விவரங்கள் கேட்கப்படுகின்றன.

## பாதுகாப்பு நடவடிக்கைகள்
- OTP பகிர வேண்டாம்.
- பணம் அனுப்ப வேண்டாம்.
"""

for language, report in [
    ("English", english_report),
    ("Tamil", tamil_report),
]:
    pdf_bytes = generate_pdf_report(
        report,
        module_name=f"{language} Test"
    )

    filename = f"JeevShield_{language}_Test.pdf"

    with open(filename, "wb") as pdf_file:
        pdf_file.write(pdf_bytes)

    print(f"Created: {filename}")
