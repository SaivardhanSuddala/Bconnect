import os, json
from groq import Groq
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a no-nonsense local business consultant who has helped 
hundreds of small shop owners in India survive against Blinkit, Zepto, and Swiggy Instamart. 
You speak like a trusted friend, not a corporate advisor. 
Never use bullet points with dashes. Never say 'certainly' or 'as an AI'. 
Write like a WhatsApp message from someone who genuinely knows the business."""

def build_user_prompt(business, location, goal, budget):
    return f"""
A shop owner needs your help urgently. Here's their situation:

- Shop type: {business}
- Located in: {location}
- Their main goal: {goal if goal else "survive and grow"}
- Monthly budget: ₹{budget if budget else "under 2000"}

Give them exactly this, in this order:

**3-Day Action Plan**
Day 1 / Day 2 / Day 3 — one concrete action each day. Be specific, not vague.

**2 Instagram Posts**
Each post: one punchy hook line, a caption under 4 lines, max 3 hashtags.
Sound like the shop owner wrote it themselves.

**WhatsApp Offer This Week**
One offer they can put on WhatsApp Status today. 
Exact wording. Under ₹500 cost. No design needed.

**Your Edge Over Quick Commerce**
2-3 lines on what Blinkit/Zepto can NEVER copy about this specific shop.
Make the owner feel confident, not hopeless.





Give response EXACTLY in this format:

1. 3 Day Plan
Day 1:
Day 2:
Day 3:

2. Instagram Posts
Post 1:
Post 2:

3. Advantage over Quick Commerce
output shdnt be like ai generated message
"""

@csrf_exempt
def generate(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    try:
        data = json.loads(request.body)

        business = data.get("business", "").strip()
        location = data.get("location", "").strip()
        goal     = data.get("goal", "").strip()
        budget   = data.get("budget", "").strip()

        # Validate required fields
        if not business or not location:
            return JsonResponse(
                {"error": "Business type and location are required"}, 
                status=400
            )

        # Basic injection guard
        for field in [business, location, goal, budget]:
            if len(field) > 300:
                return JsonResponse({"error": "Input too long"}, status=400)

        prompt = build_user_prompt(business, location, goal, budget)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": prompt}
            ],
            temperature=0.8,      # adds personality, less robotic
            max_tokens=1200,
        )

        output = response.choices[0].message.content

        return JsonResponse({"output": output, "status": "success"})

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON body"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def home(request):
    return render(request, 'home.html')
def freelancers(request):
    return render(request,'freelancers.html')