import os,json
from groq import Groq
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from langchain_core.prompts import SystemMessagePromptTemplate,HumanMessagePromptTemplate
client=Groq(api_key=os.getenv("GROQ_API_KEY"))

System_prompt=SystemMessagePromptTemplate.from_template(
    "You are an AI Assistant that helps local business scale high to compete with quick commerce"
    )

User_prompt=HumanMessagePromptTemplate.from_template(
"""
Business Type: {business}
Location: {location}
Goal: {goal}
Budget: {budget}

Generate:

1. 3 WhatsApp promotional messages (short, catchy)
2. 2 Instagram post ideas with captions
3. 1 simple low-cost offer strategy
4. A 3-day action plan

Keep everything practical and easy to execute for a small local shop.and the user shd not know this is given by AI so dont talk much like AI
""",
)

def home(request):
    return render(request,'home.html')


@csrf_exempt
def generate(request):
    if request.method == "POST":

        data = json.loads(request.body)

        business = data.get("business")
        location = data.get("location")
        goal = data.get("goal")
        budget = data.get("budget")

        
        formatted_user = User_prompt.format(
            business=business,
            location=location,
            goal=goal,
            budget=budget
        ).content

       
        messages = [
            {"role": "system", "content": System_prompt.format().content},
            {"role": "user", "content": formatted_user}
        ]

        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )

        return JsonResponse({
            "output": response.choices[0].message.content
        })
