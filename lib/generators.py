"""English content generators for Western markets"""
import random
from datetime import datetime, timedelta
from lib.ai_engine import generate_with_ai, is_ai_configured

INDUSTRIES = {
    "Food & Beverage": ["Restaurant", "Cafe", "Bar", "Bakery", "Food Truck", "Pizza Shop", "Sushi Bar", "Coffee Shop", "Juice Bar", "Ice Cream Shop"],
    "Retail": ["Clothing Store", "Shoe Store", "Gift Shop", "Pet Store", "Bookstore", "Flower Shop", "Jewelry Store", "Electronics Store", "Vintage Shop", "Gourmet Market"],
    "Services": ["Hair Salon", "Spa", "Gym", "Yoga Studio", "Nail Salon", "Car Wash", "Cleaning Service", "Photography Studio", "Tutoring Center", "Repair Shop"],
    "Health": ["Dental Clinic", "Chiropractic", "Optometry", "Physical Therapy", "Wellness Center", "Massage Therapy", "Acupuncture", "Mental Health Clinic"],
    "Other": ["Hotel", "B&B", "Real Estate", "Auto Dealership", "Event Venue", "Coworking Space", "Art Gallery", "Dance Studio"],
}

PROMO_TEMPLATES = {
    "Instagram": [
        "{emoji} {store_name} in {city} is where you need to be!\n\n{hook}\n\n{promo_content}\n\n{point1}\n{point2}\n{point3}\n\n{address}\n{cta}\n\n#{city}Food #{industry_type} #{city}Life #{tag}",

        "POV: You just discovered {store_name} {emoji}\n\n{feature}\n\n{promo_content}\n\nTag someone who needs to see this!\n\n#{city}Eats #{industry_type}Recommendation #{tag}",

        "{store_name} {emoji}\n\n{hook}\n\n{promo_content}\n\n{point1}\n{point2}\n{point3}\n\nSave this for later!\n\n#{city}HiddenGem #{industry_type} #{tag}",
    ],
    "TikTok": [
        "{hook}\n\n{store_name} in {city} is going viral!\n\n{promo_content}\n\n{point1}\n{point2}\n{point3}\n\n{address}\n\n#{city}TikTok #{industry_type}Viral #{tag}",

        "Wait for it... {store_name} did NOT disappoint!\n\n{promo_content}\n\n{feature}\n\n#{city}Food #MustTry #{tag}",

        "You NEED to try {store_name}!\n\n{hook}\n\n{promo_content}\n\n{address}\n{cta}\n\n#{city}Finds #{industry_type} #{tag}",
    ],
    "Google Business": [
        "{store_name}\n{slogan}\n\n{promo_content}\n\n{point1}\n{point2}\n{point3}\n\n{address}\n{phone}\n{hours}\n\n{cta}",

        "Welcome to {store_name}!\n\n{promo_content}\n\nWhat makes us different:\n{point1}\n{point2}\n{point3}\n\n{address}\n{phone}",
    ],
    "Facebook": [
        "{emoji} {store_name}\n\n{hook}\n\n{promo_content}\n\n{point1}\n{point2}\n{point3}\n\n{address}\n{cta}",

        "{promo_content}\n\n{store_name} in {city}!\n\n{feature}\n\n{address}\n{phone}\n\n{cta}",

        "{store_name} {emoji}\n\n{hook}\n\n{promo_content}\n\n{point1} | {point2} | {point3}\n\n{address}\n{cta}",
    ],
}

PROMO_EXTRAS = {
    "hooks": [
        "Stop scrolling! You NEED to see this!",
        "This hidden gem in {city} deserves more hype!",
        "I've been keeping this place a secret, but it's too good not to share!",
        "Best {industry_type} in {city}, hands down!",
        "This place changed my life. Seriously.",
        "Finally found my new favorite spot!",
    ],
    "ctas": [
        "Drop a comment if you've been here!",
        "Tag someone who needs to try this!",
        "Save this post for your next visit!",
        "Share with your foodie friends!",
        "Book now before it fills up!",
    ],
    "emotions": ["amazing", "incredible", "fantastic", "wonderful", "awesome", "outstanding", "brilliant", "excellent"],
    "emojis": ["🔥", "⭐", "💯", "🎉", "✨", "🌟", "❤️", "👍", "🎊", "💎"],
}

REVIEW_TEMPLATES = {
    "Google Reviews": {
        "positive": [
            "Thank you so much for your wonderful review! We're thrilled to hear you had a great experience at {store_name}. Your kind words mean the world to us. We look forward to welcoming you back soon!",
            "We really appreciate you taking the time to leave such a thoughtful review! It's feedback like yours that motivates our team to keep delivering the best experience possible. See you next time at {store_name}!",
            "What a fantastic review - thank you! We're so glad you enjoyed your visit. The entire {store_name} team works hard to create memorable experiences, and we're happy we delivered for you!",
        ],
        "neutral": [
            "Thank you for your honest feedback. We take all reviews seriously and would love to learn more about how we can improve. Please feel free to reach out to us directly so we can make your next visit even better.",
            "We appreciate you sharing your experience. We're always looking for ways to improve, and your feedback helps us do that. We hope you'll give us another chance to exceed your expectations.",
        ],
        "negative": [
            "We're truly sorry to hear about your experience. This doesn't reflect the standard we strive for at {store_name}. We'd love the opportunity to make things right. Please contact us directly so we can address your concerns personally.",
            "Thank you for bringing this to our attention. We sincerely apologize for falling short of your expectations. We're taking immediate steps to improve and would appreciate the chance to earn back your trust.",
        ],
    },
    "Yelp": {
        "positive": [
            "Thanks for the awesome review! We're so happy you loved {store_name}. Your support means everything to us. Can't wait to see you again!",
            "Wow, thank you for such a detailed and positive review! We're thrilled you had a great time. The team at {store_name} appreciates your kind words!",
        ],
        "neutral": [
            "Thank you for your feedback! We're always working to improve and your input helps. We hope to see you again soon!",
        ],
        "negative": [
            "We're sorry your experience didn't meet expectations. We'd love to make it right. Please reach out to us directly so we can discuss this further.",
        ],
    },
    "TripAdvisor": {
        "positive": [
            "Thank you for this wonderful review! We're delighted you enjoyed your time at {store_name}. Reviews like yours help other travelers discover us!",
        ],
        "neutral": [
            "Thank you for sharing your experience. We value all feedback and are constantly working to improve our service.",
        ],
        "negative": [
            "We sincerely apologize for your experience. This is not the standard we aim for. We'd appreciate the opportunity to discuss this with you directly.",
        ],
    },
}

ACTIVITY_TEMPLATES = {
    "Grand Opening": {
        "name": "Grand Opening Event",
        "phases": [
            {"name": "Pre-Launch (7 Days Before)", "tasks": [
                "Create social media countdown posts",
                "Send email blast to existing contacts",
                "Partner with local influencers for previews",
                "Set up Google Business profile with opening date",
                "Distribute flyers in the neighborhood",
                "Create a Facebook event page",
            ]},
            {"name": "Opening Day", "tasks": [
                "Ribbon cutting ceremony",
                "First {gift_count} customers get {gift_item}",
                "Opening day discount: {discount}",
                "Photo booth for social media sharing",
                "Live music or entertainment",
                "Refreshments and samples",
            ]},
            {"name": "Post-Opening (Days 2-14)", "tasks": [
                "Share customer photos and reviews",
                "Post opening day recap content",
                "Launch loyalty program sign-ups",
                "Follow up with email thank-you notes",
                "Gather feedback and testimonials",
            ]},
        ],
        "budget_items": ["Signage & Decor", "Giveaways", "Marketing Materials", "Entertainment", "Refreshments"],
    },
    "Holiday Sale": {
        "name": "{holiday} Sale Event",
        "phases": [
            {"name": "Pre-Sale (3-5 Days)", "tasks": [
                "Design holiday-themed social media posts",
                "Create email campaign with sale preview",
                "Update website with holiday offers",
                "Prepare in-store decorations",
            ]},
            {"name": "Sale Period", "tasks": [
                "Holiday special: {discount}",
                "Spend ${amount}+ and get {gift_item}",
                "Share your visit on social media for {bonus_item}",
                "Referral bonus: bring a friend, both get {referral_bonus}",
            ]},
            {"name": "Post-Sale", "tasks": [
                "Send thank-you emails with next visit discount",
                "Share sale highlights on social media",
                "Analyze sales data and customer feedback",
                "Plan next promotion based on learnings",
            ]},
        ],
        "budget_items": ["Decorations", "Giveaways", "Marketing", "Staff Overtime"],
    },
    "Member Appreciation Day": {
        "name": "VIP Member Appreciation Day",
        "phases": [
            {"name": "Invitation (3 Days Before)", "tasks": [
                "Send personalized email invitations",
                "Create exclusive member-only social media group",
                "Prepare VIP gift bags",
            ]},
            {"name": "Event Day", "tasks": [
                "Members-only discount: {discount} off",
                "Double loyalty points on all purchases",
                "Exclusive preview of new products/services",
                "Complimentary refreshments",
                "Raffle prizes for members",
            ]},
            {"name": "Follow-Up", "tasks": [
                "Send thank-you notes to attendees",
                "Share event photos on social media",
                "Offer special incentive for members who missed it",
                "Collect feedback for future events",
            ]},
        ],
        "budget_items": ["Gift Bags", "Refreshments", "Raffle Prizes", "Decorations"],
    },
    "Clearance Sale": {
        "name": "End of Season Clearance",
        "phases": [
            {"name": "Preparation", "tasks": [
                "Inventory audit and markdown pricing",
                "Create eye-catching sale signage",
                "Plan social media teasers",
                "Set up clearance section in-store",
            ]},
            {"name": "Sale Period", "tasks": [
                "Up to {discount} off selected items",
                "Buy {buy_count}, get {gift_count} free",
                "Daily flash deals during {time_slot}",
                "Spend ${amount}+ for extra {deduction} off",
            ]},
            {"name": "Final Push", "tasks": [
                "Last {days} days - prices slashed further",
                "Bundle deals on remaining stock",
                "Social media countdown to sale end",
                "Final inventory count and restock planning",
            ]},
        ],
        "budget_items": ["Signage", "Marketing", "Staff Scheduling"],
    },
    "Anniversary Celebration": {
        "name": "{years} Year Anniversary Celebration",
        "phases": [
            {"name": "Build-Up (7 Days Before)", "tasks": [
                "Daily countdown posts on social media",
                "Share business milestones and memories",
                "Email exclusive early access to loyal customers",
                "Partner with local businesses for cross-promotion",
            ]},
            {"name": "Celebration Day", "tasks": [
                "Anniversary special: {discount} off everything",
                "Spend ${amount}+ and enter raffle for {prize_list}",
                "Free gift with every purchase",
                "Loyalty members get extra {bonus_item}",
                "Photo opportunities and social media contest",
            ]},
            {"name": "Thank You Period", "tasks": [
                "Publish thank-you post with highlights",
                "Share customer testimonials and memories",
                "Launch new loyalty program tier",
                "Start planning for next year",
            ]},
        ],
        "budget_items": ["Decorations", "Prizes", "Giveaways", "Marketing", "Entertainment"],
    },
}

SLOGAN_TEMPLATES = {
    "Food & Beverage": [
        "{store_name} - Where Every Bite Tells a Story",
        "Taste the Difference at {store_name}",
        "{store_name}: Crafted with Love, Served with Pride",
        "Your New Favorite Spot in {city}",
        "{store_name} - Good Food, Good Mood",
        "Fresh, Flavorful, {store_name}",
        "Come Hungry, Leave Happy - {store_name}",
        "{store_name}: Where {city} Comes to Eat",
    ],
    "Retail": [
        "{store_name} - Style Starts Here",
        "Discover Something Special at {store_name}",
        "{store_name}: Curated for You",
        "Quality You Can Trust, Prices You'll Love",
        "{store_name} - Your Style, Our Passion",
        "Shop Small, Think Big - {store_name}",
        "Find Your Perfect at {store_name}",
        "{store_name}: Where {city} Shops",
    ],
    "Services": [
        "{store_name} - Excellence in Every Detail",
        "Your Satisfaction, Our Priority - {store_name}",
        "{store_name}: Where Quality Meets Care",
        "Trust the Experts at {store_name}",
        "{store_name} - We Make It Better",
        "Professional Care, Personal Touch - {store_name}",
        "Choose {store_name}, Choose Quality",
        "{store_name}: Where {city} Gets Pampered",
    ],
    "Health": [
        "{store_name} - Your Health, Our Mission",
        "Caring for {city}, One Patient at a Time",
        "{store_name}: Where Wellness Begins",
        "Your Smile Starts at {store_name}",
        "{store_name} - Expert Care, Compassionate Service",
        "Healthy Living Starts Here - {store_name}",
        "{store_name}: Because You Deserve the Best",
    ],
    "Other": [
        "{store_name} - Experience the Difference",
        "More Than Just a Business - {store_name}",
        "{store_name}: Where {city} Comes Together",
        "Making Moments Matter - {store_name}",
        "{store_name} - Quality You Can Count On",
        "Discover {store_name}, Discover Excellence",
    ],
}

CONTENT_CALENDAR = {
    "Instagram": {
        "content_types": [
            {"type": "Behind the Scenes", "desc": "Show your workspace, process, or team", "best_time": "11:00 AM or 7:00 PM"},
            {"type": "Product Showcase", "desc": "Highlight your best products or services", "best_time": "12:00 PM or 6:00 PM"},
            {"type": "Customer Story", "desc": "Share a customer testimonial or review", "best_time": "1:00 PM or 8:00 PM"},
            {"type": "Tips & Tricks", "desc": "Share industry knowledge or helpful tips", "best_time": "9:00 AM or 5:00 PM"},
            {"type": "Promotion", "desc": "Announce a special offer or discount", "best_time": "12:00 PM or 7:00 PM"},
            {"type": "Team Spotlight", "desc": "Introduce a team member or share company culture", "best_time": "10:00 AM or 6:00 PM"},
            {"type": "Community", "desc": "Engage with local events or partner businesses", "best_time": "11:00 AM or 8:00 PM"},
        ],
        "hashtags": ["#{city}Business", "#{industry_type}", "#{city}Local", "#SmallBusiness", "#ShopLocal", "#{city}Life"],
    },
    "TikTok": {
        "content_types": [
            {"type": "Day in the Life", "desc": "A typical day at your business", "best_time": "12:00 PM or 7:00 PM"},
            {"type": "How It's Made", "desc": "Show your process or craft", "best_time": "11:00 AM or 8:00 PM"},
            {"type": "Before & After", "desc": "Transformation or results showcase", "best_time": "6:00 PM or 9:00 PM"},
            {"type": "Customer Reaction", "desc": "Real customer reactions or testimonials", "best_time": "7:00 PM or 10:00 PM"},
            {"type": "Trending Audio", "desc": "Use trending sounds with your content", "best_time": "12:00 PM or 8:00 PM"},
            {"type": "Educational", "desc": "Share tips or facts about your industry", "best_time": "10:00 AM or 6:00 PM"},
            {"type": "Promo/Haul", "desc": "Showcase deals or new arrivals", "best_time": "5:00 PM or 9:00 PM"},
        ],
        "hashtags": ["#{city}Tok", "#SmallBusinessTok", "#{industry_type}", "#fyp", "#viral", "#{city}Finds"],
    },
}

SCRIPT_TEMPLATES = {
    "Facebook Posts": {
        "Daily": [
            "Good morning, {city}! {store_name} is open and ready to serve you today. Stop by and say hi! {emoji}\n\n{promo}\n\n{address}",
            "Happy {day}! Here at {store_name}, we're celebrating with {recommend}. Come check it out!\n\n{address}\n{phone}",
            "Another beautiful day in {city}! We're grateful for every customer who walks through our doors at {store_name}. Thank you for your support! {emoji}",
        ],
        "Promotional": [
            "{emoji} BIG NEWS! {store_name} is having a sale!\n\n{promo}\n\n{point1}\n{point2}\n{point3}\n\nDon't miss out! Valid through {event_time}.\n\n{address}",
            "You won't want to miss this! {store_name} is offering {promo}!\n\n{point1}\n{point2}\n{point3}\n\n{cta}\n\n{address}\n{phone}",
        ],
        "Review Sharing": [
            "We love hearing from our customers! {emoji}\n\n\"{review_content}\"\n\nThank you for choosing {store_name}. Your feedback means everything to us!",
        ],
    },
    "Community Messages": {
        "Welcome": [
            "Welcome to the {store_name} community! {emoji}\n\nWe're so glad you're here. This is your spot for:\n- Exclusive deals and early access\n- Behind-the-scenes content\n- Community events and meetups\n\nFeel free to introduce yourself!",
        ],
        "Promotion": [
            "{emoji} Community exclusive!\n\n{store_name} members get special access to:\n{promo}\n\nThis offer is only for our community members. Don't share outside! {emoji}\n\n{event_time}\n\nRSVP by commenting below!",
        ],
        "Engagement": [
            "Hey {store_name} fam! Quick question for you:\n\n{question}\n\nDrop your answer below! Most popular choice gets a special surprise next time you visit! {emoji}",
        ],
    },
    "Direct Messages": {
        "First Contact": [
            "Hi there! Thanks for reaching out to {store_name}. We're happy to help!\n\n{slogan}\n\nHow can we assist you today?",
        ],
        "Follow Up": [
            "Hi! Just following up on your inquiry about {service}. We currently have a great offer: {promo}\n\nWould you like to book an appointment or have any questions?",
        ],
        "Customer Retention": [
            "Hi! We noticed it's been a while since your last visit to {store_name}. We miss you! {emoji}\n\nWe've got some exciting new things we think you'd love: {new_item}\n\nCome by anytime - we'd love to see you!",
        ],
    },
}


def _try_ai_generate(tool_type: str, params: dict, template_func) -> dict:
    if is_ai_configured():
        success, content, error = generate_with_ai(tool_type, params)
        if success and content:
            result = _parse_ai_result(tool_type, content, params)
            result["source"] = "ai"
            return result
        else:
            print(f"[AI] {tool_type} generation failed: {error}, falling back to templates")
    result = template_func(params)
    result["source"] = "template"
    return result


def _parse_ai_result(tool_type: str, content: str, params: dict) -> dict:
    if tool_type == "slogan":
        lines = [l.strip() for l in content.strip().split("\n") if l.strip() and not l.strip().startswith("#")]
        lines = [l.lstrip("0123456789.-) ") for l in lines if len(l) < 80]
        return {"tool": "Slogans", "industry": params.get("industry", ""), "results": lines[:8], "tips": []}
    elif tool_type == "activity":
        phases = _parse_activity_from_ai(content)
        return {"tool": "Event Planning", "activity_type": params.get("activity_type", ""), "name": f"{params.get('store_name', '')} Event Plan", "store_name": params.get("store_name", ""), "phases": phases, "budget_items": [], "tips": []}
    elif tool_type == "calendar":
        calendar = _parse_calendar_from_ai(content, params)
        return {"tool": "Content Calendar", "platform": params.get("platform", ""), "days": params.get("days", 7), "calendar": calendar, "tips": []}
    else:
        results = _split_ai_results(content)
        return {"tool": tool_type, "results": results, "tips": []}


def _split_ai_results(content: str) -> list:
    import re
    parts = re.split(r'(?=Option\s*[123])', content)
    results = [p.strip() for p in parts if p.strip() and len(p.strip()) > 20]
    if len(results) < 2:
        parts = content.split("\n\n")
        results = [p.strip() for p in parts if p.strip() and len(p.strip()) > 20]
    return results[:3] if results else [content.strip()]


def _parse_calendar_from_ai(content: str, params: dict) -> list:
    import re
    days = int(params.get("days", 7))
    start_date = datetime.now()
    weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    calendar = []
    lines = [l.strip() for l in content.strip().split("\n") if l.strip()]
    table_rows = []
    for line in lines:
        if re.match(r'^[\|\-\+\s]+$', line) or '---' in line:
            continue
        if '|' in line:
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if len(cells) >= 3:
                table_rows.append(cells)
    if table_rows:
        for i, cells in enumerate(table_rows[:days]):
            current_date = start_date + timedelta(days=i)
            calendar.append({
                "day": i + 1,
                "date": cells[0] if len(cells) > 0 else current_date.strftime("%b %d"),
                "weekday": cells[1] if len(cells) > 1 else weekdays[current_date.weekday()],
                "content_type": cells[2] if len(cells) > 2 else "",
                "best_time": cells[3] if len(cells) > 3 else "",
                "title_suggestion": cells[4] if len(cells) > 4 else "",
                "hashtags": [],
            })
    else:
        for i in range(days):
            current_date = start_date + timedelta(days=i)
            calendar.append({
                "day": i + 1,
                "date": current_date.strftime("%b %d"),
                "weekday": weekdays[current_date.weekday()],
                "content_type": "General Content",
                "best_time": "12:00 PM",
                "title_suggestion": f"Day {i+1} Content",
                "hashtags": [],
            })
    return calendar


def _parse_activity_from_ai(content: str) -> list:
    import re
    phases = []
    sections = re.split(r'\n(?=#{1,3}\s|[*]{2}[^*]|[\d]+[.])', content)
    if len(sections) >= 2:
        for section in sections:
            section = section.strip()
            if not section:
                continue
            lines = section.split('\n')
            name = lines[0].strip().lstrip('#').strip('*').strip()
            tasks = [l.strip().lstrip('-* ').strip() for l in lines[1:] if l.strip() and len(l.strip()) > 2]
            if name and tasks:
                phases.append({"name": name, "tasks": tasks})
            elif name:
                phases.append({"name": name, "tasks": [section]})
    if not phases:
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        for i, para in enumerate(paragraphs):
            lines = para.split('\n')
            name = lines[0].strip().lstrip('#').strip('*').strip()[:40] or f"Phase {i+1}"
            tasks = [l.strip().lstrip('-* ').strip() for l in lines[1:] if l.strip()]
            if not tasks:
                tasks = [para]
            phases.append({"name": name, "tasks": tasks})
    return phases if phases else [{"name": "Event Plan", "tasks": [content]}]


def generate_promo(params: dict) -> dict:
    platform = params.get("platform", "Instagram")
    industry = params.get("industry", "Food & Beverage")
    store_name = params.get("store_name", "My Business")
    city = params.get("city", "Local")

    industry_type = random.choice(INDUSTRIES.get(industry, ["Business"]))
    templates = PROMO_TEMPLATES.get(platform, PROMO_TEMPLATES["Facebook"])

    results = []
    for tmpl in templates[:3]:
        text = tmpl.format(
            store_name=store_name,
            industry_type=industry_type,
            industry_short=industry,
            city=city,
            area=params.get("area", "downtown"),
            address=params.get("address", "Visit us!"),
            phone=params.get("phone", "Contact us!"),
            hours=params.get("hours", "Mon-Sat 9AM-9PM"),
            feature=params.get("feature", "Best quality, great service, amazing atmosphere"),
            slogan=params.get("slogan", f"The best {industry} in {city}"),
            point1=params.get("point1", f"Premium {industry_type} quality"),
            point2=params.get("point2", "Cozy atmosphere, perfect for photos"),
            point3=params.get("point3", "Friendly service, great value"),
            promo_content=params.get("activity", "Special offer available now! Visit us today."),
            hook=random.choice(PROMO_EXTRAS["hooks"]).format(city=city, industry_type=industry_type),
            cta=random.choice(PROMO_EXTRAS["ctas"]),
            emotion=random.choice(PROMO_EXTRAS["emotions"]),
            emoji=random.choice(PROMO_EXTRAS["emojis"]),
            tag=params.get("tag", f"{industry}Guide"),
        )
        results.append(text)

    return {
        "platform": platform,
        "tool": "Promotional Copy",
        "results": results,
        "tips": _get_platform_tips(platform),
    }


def generate_review_reply(params: dict) -> dict:
    platform = params.get("platform", "Google Reviews")
    review_type = params.get("review_type", "positive")
    store_name = params.get("store_name", "Our Business")

    templates = REVIEW_TEMPLATES.get(platform, REVIEW_TEMPLATES["Google Reviews"])
    type_templates = templates.get(review_type, templates["positive"])

    results = []
    for tmpl in type_templates[:3]:
        text = tmpl.format(store_name=store_name)
        results.append(text)

    return {
        "platform": platform,
        "tool": "Review Reply",
        "review_type": review_type,
        "results": results,
        "tips": [
            "Reply within 24 hours for best impression",
            "For negative reviews, stay professional and offer solutions",
            "Include your business name for SEO benefits",
            "Thank positive reviewers and invite them back",
        ],
    }


def generate_activity(params: dict) -> dict:
    activity_type = params.get("activity_type", "Grand Opening")
    store_name = params.get("store_name", "My Business")
    industry = params.get("industry", "Food & Beverage")
    city = params.get("city", "Local")

    template = ACTIVITY_TEMPLATES.get(activity_type, ACTIVITY_TEMPLATES["Grand Opening"])

    name = template["name"].format(
        holiday=params.get("holiday", "Black Friday"),
        years=params.get("years", "1"),
    )

    defaults = {
        "gift_count": "50", "gift_item": "free gift bag", "discount": "20% off",
        "bonus_item": "free sample", "prize_list": "Grand Prize: $500 gift card; 2nd: $200 gift card; 3rd: $100 gift card",
        "amount": "100", "deduction": "15", "buy_count": "2",
        "gift_count_str": "1", "time_slot": "2PM-5PM", "days": "3",
        "referral_bonus": "$10 off", "charge_amount": "250",
        "bonus_amount": "50", "event_time": "This Saturday all day",
    }
    fmt = {**defaults, **{k: v for k, v in params.items() if v}}

    phases = []
    for phase in template["phases"]:
        tasks = []
        for task in phase["tasks"]:
            try:
                t = task.format(**fmt)
            except KeyError:
                t = task
            tasks.append(t)
        phases.append({"name": phase["name"], "tasks": tasks})

    return {
        "tool": "Event Planning",
        "activity_type": activity_type,
        "name": name,
        "store_name": store_name,
        "phases": phases,
        "budget_items": template["budget_items"],
        "tips": [
            "Start promoting at least 1-2 weeks in advance",
            "Set a realistic budget and stick to it",
            "Prepare enough staff and materials",
            "Collect customer emails for future marketing",
            "Document everything for social media content",
        ],
    }


def generate_slogan(params: dict) -> dict:
    industry = params.get("industry", "Other")
    store_name = params.get("store_name", "My Business")
    city = params.get("city", "Local")

    templates = SLOGAN_TEMPLATES.get(industry, SLOGAN_TEMPLATES["Other"])

    results = []
    for tmpl in templates:
        text = tmpl.format(store_name=store_name, city=city, industry_short=industry)
        results.append(text)

    random.shuffle(results)

    return {
        "tool": "Slogans",
        "industry": industry,
        "results": results[:8],
        "tips": [
            "Keep it short - 8 words or fewer works best",
            "Make it memorable and easy to say",
            "Highlight what makes you unique",
            "Test it with friends and family first",
        ],
    }


def generate_content_calendar(params: dict) -> dict:
    platform = params.get("platform", "Instagram")
    industry = params.get("industry", "Food & Beverage")
    store_name = params.get("store_name", "My Business")
    city = params.get("city", "Local")
    days = int(params.get("days", 7))

    platform_data = CONTENT_CALENDAR.get(platform, CONTENT_CALENDAR["Instagram"])
    content_types = platform_data["content_types"]

    calendar = []
    start_date = datetime.now()
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        ct = content_types[i % len(content_types)]
        hashtags = [h.format(city=city, industry_type=random.choice(INDUSTRIES.get(industry, ["Business"])))
                    for h in platform_data["hashtags"][:3]]

        calendar.append({
            "day": i + 1,
            "date": current_date.strftime("%b %d"),
            "weekday": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][current_date.weekday()],
            "content_type": ct["type"],
            "description": ct["desc"],
            "best_time": ct["best_time"],
            "hashtags": hashtags,
            "title_suggestion": _generate_content_title(ct["type"], store_name, industry, city),
        })

    return {
        "tool": "Content Calendar",
        "platform": platform,
        "days": days,
        "calendar": calendar,
        "tips": [
            f"Best {platform} posting times: weekdays 11AM-1PM and 6PM-8PM",
            "Stay consistent - don't skip days",
            "Mix content types to keep it fresh",
            "Engage with comments within the first hour",
        ],
    }


def generate_scripts(params: dict) -> dict:
    script_type = params.get("script_type", "Facebook Posts")
    scene = params.get("scene", "Daily")
    store_name = params.get("store_name", "My Business")
    industry = params.get("industry", "Food & Beverage")
    city = params.get("city", "Local")

    templates = SCRIPT_TEMPLATES.get(script_type, {})
    scene_templates = templates.get(scene, [])

    if not scene_templates:
        available_scenes = list(templates.keys())
        return {
            "tool": "Engagement Scripts",
            "script_type": script_type,
            "error": f"Scene '{scene}' not found. Available: {', '.join(available_scenes)}",
            "available_scenes": available_scenes,
        }

    results = []
    for tmpl in scene_templates:
        text = tmpl.format(
            store_name=store_name,
            industry=industry,
            industry_short=industry,
            city=city,
            address=params.get("address", "Visit us!"),
            phone=params.get("phone", "Contact us!"),
            promo=params.get("activity", "Amazing deals available now!"),
            recommend=params.get("recommend", "today's special"),
            next_event=params.get("next_event", "weekend sale"),
            event_name=params.get("event_name", "Special Event"),
            event_time=params.get("event_time", "This Saturday"),
            point1=params.get("point1", "Great deals"),
            point2=params.get("point2", "Free gifts"),
            point3=params.get("point3", "Limited time only"),
            slogan=params.get("slogan", f"Where {city} comes for {industry}"),
            service=params.get("service", "services"),
            new_item=params.get("new_item", "products"),
            group_bonus=params.get("group_bonus", "extra 10% off"),
            secret_word=params.get("secret_word", "VIP"),
            bonus=params.get("bonus", "exclusive discount"),
            review_content=params.get("review_content", "Amazing experience! Will definitely come back!"),
            emoji=random.choice([chr(128075), chr(128077), chr(9996)]),
            day=random.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]),
            question=params.get("question", "What's your favorite product/service of ours?"),
        )
        results.append(text)

    return {
        "tool": "Engagement Scripts",
        "script_type": script_type,
        "scene": scene,
        "results": results,
        "tips": _get_script_tips(script_type),
    }


def _generate_content_title(content_type: str, store_name: str, industry: str, city: str) -> str:
    titles = {
        "Behind the Scenes": [f"A Day at {store_name}", f"How We Do It at {store_name}", f"Behind the Scenes at {store_name}"],
        "Product Showcase": [f"Our Best Sellers at {store_name}", f"You Need to See This!", f"New Arrivals at {store_name}"],
        "Customer Story": [f"What Our Customers Say", f"Another Happy Customer!", f"Real Reviews, Real Results"],
        "Tips & Tricks": [f"{industry} Tips You Need to Know", f"Pro Tips from {store_name}", f"Did You Know?"],
        "Promotion": [f"Special Offer at {store_name}!", f"Don't Miss This Deal!", f"Limited Time Only!"],
        "Team Spotlight": [f"Meet the {store_name} Team", f"The People Behind {store_name}", f"Team Spotlight"],
        "Community": [f"Supporting {city} Local", f"Community Love", f"{city} Strong"],
        "Day in the Life": [f"A Day at {store_name}", f"Running a {industry} Business", f"Daily Vlog"],
        "How It's Made": [f"How We Make It", f"The Process Behind {store_name}", f"Crafted with Care"],
        "Before & After": [f"The Transformation", f"Before vs After", f"See the Difference!"],
        "Customer Reaction": [f"Customer Reaction!", f"Their Face Says It All", f"Real Reactions"],
        "Trending Audio": [f"Trending at {store_name}", f"Using This Trend", f"Viral Moment"],
        "Educational": [f"{industry} 101", f"Things You Didn't Know", f"Learn Something New"],
        "Promo/Haul": [f"Haul at {store_name}", f"What's On Sale", f"Deals You Can't Miss"],
    }
    type_titles = titles.get(content_type, [f"{store_name} Latest"])
    return random.choice(type_titles)


def _get_platform_tips(platform: str) -> list:
    tips = {
        "Instagram": [
            "Use 20-30 relevant hashtags for maximum reach",
            "Post high-quality images with good lighting",
            "Write engaging captions with a clear CTA",
            "Best times: weekdays 11AM-1PM and 7PM-9PM",
            "Use Stories and Reels for extra visibility",
        ],
        "TikTok": [
            "Hook viewers in the first 3 seconds",
            "Keep videos 15-60 seconds for best engagement",
            "Use trending sounds and effects",
            "Post at least 1-3 times per day",
            "Engage with comments to boost algorithm",
        ],
        "Google Business": [
            "Keep your profile updated with accurate hours",
            "Respond to all reviews within 24 hours",
            "Post weekly updates and offers",
            "Add high-quality photos regularly",
            "Use keywords naturally in your description",
        ],
        "Facebook": [
            "Post 3-5 times per week for best engagement",
            "Use Facebook Events for promotions",
            "Go live to connect with your audience",
            "Share user-generated content",
            "Respond to messages within 1 hour",
        ],
    }
    return tips.get(platform, ["Stay consistent and engage with your audience"])


def _get_script_tips(script_type: str) -> list:
    tips = {
        "Facebook Posts": [
            "Keep posts concise - 1-3 paragraphs max",
            "Use emojis to break up text",
            "Include a clear call-to-action",
            "Post during peak hours (9AM, 12PM, 7PM)",
        ],
        "Community Messages": [
            "Be genuine and conversational",
            "Offer exclusive value to community members",
            "Encourage engagement with questions",
            "Don't over-promote - mix value and promotion",
        ],
        "Direct Messages": [
            "Respond within 1 hour during business hours",
            "Personalize each message",
            "Be helpful, not pushy",
            "Follow up within 48 hours if no response",
        ],
    }
    return tips.get(script_type, ["Be authentic and engaging"])


TOOLS = {
    "promo": {"name": "Promotional Copy", "func": lambda p: _try_ai_generate("promo", p, generate_promo), "desc": "Generate Instagram, TikTok, Google Business & Facebook copy"},
    "review": {"name": "Review Reply", "func": lambda p: _try_ai_generate("review", p, generate_review_reply), "desc": "Generate replies for Google, Yelp & TripAdvisor reviews"},
    "activity": {"name": "Event Planning", "func": lambda p: _try_ai_generate("activity", p, generate_activity), "desc": "Create complete event plans with timelines"},
    "slogan": {"name": "Slogan Generator", "func": lambda p: _try_ai_generate("slogan", p, generate_slogan), "desc": "Generate catchy slogans for your business"},
    "calendar": {"name": "Content Calendar", "func": lambda p: _try_ai_generate("calendar", p, generate_content_calendar), "desc": "Plan 7/14/30 days of social media content"},
    "scripts": {"name": "Engagement Scripts", "func": lambda p: _try_ai_generate("scripts", p, generate_scripts), "desc": "Generate Facebook, community & DM scripts"},
}
