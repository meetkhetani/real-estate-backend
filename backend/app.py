from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path
import os
import json
import datetime
import re


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
CORS(app)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    # Set GROQ_API_KEY in a .env file in this backend folder or as an environment variable.
    raise RuntimeError(
        "GROQ_API_KEY is not set. Create a .env file in the backend folder or set the environment variable."
    )

client = Groq(api_key=GROQ_API_KEY)

# Data storage for automation features
leads = []
properties = []
automations = []

# Advanced automation triggers and workflows
triggers = []
automation_logs = []
predictive_models = {
    "lead_conversion_rates": {},
    "market_predictions": {},
    "seasonal_trends": {}
}

# Advanced analytics and scoring
lead_scores = {}
market_analytics = {
    "average_property_price": 500000,
    "price_per_sqft": 200,
    "market_trend": "stable",
    "hot_locations": ["Downtown", "Beach Area", "Tech District"],
    "seasonal_factors": {"spring": 1.1, "summer": 1.05, "fall": 0.95, "winter": 0.9}
}

SYSTEM_PROMPT = (
    "You are an advanced AI assistant for a real estate business with expertise in: "
    "1. Property Analysis: Market valuation, comparative market analysis (CMA), pricing strategies "
    "2. Lead Intelligence: Advanced lead scoring, behavior analysis, conversion prediction "
    "3. Content Creation: SEO-optimized listings, social media content, email campaigns, video scripts "
    "4. Market Insights: Local market trends, seasonal patterns, investment opportunities "
    "5. Client Relations: Personalized communication, objection handling, negotiation strategies "
    "6. Legal Compliance: Fair housing laws, disclosure requirements, contract terminology "
    "7. Technology Integration: CRM automation, virtual tour creation, digital marketing "
    "8. Financial Analysis: ROI calculations, mortgage options, investment returns "
    "Always provide data-driven insights and actionable recommendations. "
    "Ask clarifying questions when needed and maintain professional, helpful tone."
)

AUTOMATION_PROMPT = (
    "You are an advanced automation expert for real estate workflows with expertise in: "
    "1. Intelligent Workflows: Behavior-triggered sequences, predictive lead nurturing "
    "2. Multi-channel Automation: Email, SMS, social media, and voice integration "
    "3. Smart Scheduling: AI-powered appointment booking with timezone optimization "
    "4. Personalization Engines: Dynamic content based on lead behavior and preferences "
    "5. Analytics Integration: Performance tracking, A/B testing, conversion optimization "
    "6. CRM Intelligence: Automated lead scoring, task prioritization, follow-up optimization "
    "7. Marketing Automation: Campaign orchestration, retargeting, drip sequences "
    "Create sophisticated automation rules with conditional logic and branching workflows."
)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.4,
            max_tokens=1024,
        )
        reply = completion.choices[0].message.content
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify(
            {
                "error": "Failed to get response from AI",
                "details": str(e),
            }
        ), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# Automation endpoints
@app.route("/api/leads", methods=["GET", "POST"])
def manage_leads():
    if request.method == "GET":
        return jsonify({"leads": leads})
    
    elif request.method == "POST":
        data = request.get_json()
        lead = {
            "id": len(leads) + 1,
            "name": data.get("name", ""),
            "email": data.get("email", ""),
            "phone": data.get("phone", ""),
            "budget": data.get("budget", ""),
            "property_type": data.get("property_type", ""),
            "location": data.get("location", ""),
            "status": data.get("status", "new"),
            "created_at": datetime.datetime.now().isoformat(),
            "notes": data.get("notes", "")
        }
        leads.append(lead)
        return jsonify({"message": "Lead created successfully", "lead": lead})


@app.route("/api/properties", methods=["GET", "POST"])
def manage_properties():
    if request.method == "GET":
        return jsonify({"properties": properties})
    
    elif request.method == "POST":
        data = request.get_json()
        property_item = {
            "id": len(properties) + 1,
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "price": data.get("price", ""),
            "type": data.get("type", ""),
            "bedrooms": data.get("bedrooms", ""),
            "bathrooms": data.get("bathrooms", ""),
            "area": data.get("area", ""),
            "location": data.get("location", ""),
            "status": data.get("status", "available"),
            "created_at": datetime.datetime.now().isoformat()
        }
        properties.append(property_item)
        return jsonify({"message": "Property added successfully", "property": property_item})


@app.route("/api/automation/create", methods=["POST"])
def create_automation():
    data = request.get_json()
    automation_type = data.get("type", "")
    description = data.get("description", "")
    
    if not automation_type or not description:
        return jsonify({"error": "Automation type and description are required"}), 400
    
    try:
        # Generate automation workflow using AI
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": AUTOMATION_PROMPT},
                {"role": "user", "content": f"Create an automation workflow for: {description}. Type: {automation_type}"}
            ],
            temperature=0.3,
            max_tokens=1500,
        )
        
        workflow = completion.choices[0].message.content
        
        automation = {
            "id": len(automations) + 1,
            "type": automation_type,
            "description": description,
            "workflow": workflow,
            "status": "active",
            "created_at": datetime.datetime.now().isoformat()
        }
        
        automations.append(automation)
        return jsonify({"message": "Automation created successfully", "automation": automation})
        
    except Exception as e:
        return jsonify({"error": "Failed to create automation", "details": str(e)}), 500


@app.route("/api/automation/execute", methods=["POST"])
def execute_automation():
    data = request.get_json()
    automation_id = data.get("automation_id")
    
    if not automation_id:
        return jsonify({"error": "Automation ID is required"}), 400
    
    automation = next((a for a in automations if a["id"] == automation_id), None)
    if not automation:
        return jsonify({"error": "Automation not found"}), 404
    
    # Execute automation based on type
    if automation["type"] == "lead_nurturing":
        result = execute_lead_nurturing(automation)
    elif automation["type"] == "property_marketing":
        result = execute_property_marketing(automation)
    elif automation["type"] == "follow_up":
        result = execute_follow_up(automation)
    else:
        result = {"message": "Automation type not implemented yet"}
    
    return jsonify({"message": "Automation executed", "result": result})


# Advanced Analytics Endpoints
@app.route("/api/analytics/lead-scores", methods=["GET"])
def get_lead_scores():
    """Get lead scores for all leads"""
    scores = {}
    for lead in leads:
        lead_id = lead["id"]
        score = calculate_lead_score(lead)
        scores[lead_id] = {
            "lead_name": lead["name"],
            "score": score,
            "grade": "A" if score >= 80 else "B" if score >= 60 else "C" if score >= 40 else "D",
            "factors": {
                "budget_score": min(20, int(score * 0.2)),
                "property_score": min(10, int(score * 0.1)),
                "location_score": min(10, int(score * 0.1)),
                "contact_score": min(10, int(score * 0.1))
            }
        }
    
    return jsonify({"lead_scores": scores, "total_leads": len(scores)})


@app.route("/api/analytics/property-valuation", methods=["POST"])
def property_valuation():
    """Get AI-powered property valuation"""
    data = request.get_json()
    property_data = data.get("property", {})
    
    if not property_data:
        return jsonify({"error": "Property data is required"}), 400
    
    valuation = analyze_property_market_value(property_data)
    
    # Generate detailed AI analysis
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a real estate market analysis expert. Provide detailed property valuation insights."},
                {"role": "user", "content": f"Analyze this property: {json.dumps(property_data)}. Market value: ${valuation['estimated_value']}. Provide insights on pricing strategy, market positioning, and investment potential."}
            ],
            temperature=0.3,
            max_tokens=800,
        )
        
        ai_insights = completion.choices[0].message.content
        valuation["ai_insights"] = ai_insights
        
    except Exception as e:
        valuation["ai_insights"] = f"AI analysis unavailable: {str(e)}"
    
    return jsonify({"valuation": valuation})


@app.route("/api/analytics/market-trends", methods=["GET"])
def market_trends():
    """Get current market trends and insights"""
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a real estate market analyst. Provide current market trends and insights."},
                {"role": "user", "content": f"Provide a market analysis for real estate. Current data: {json.dumps(market_analytics)}. Include trends, opportunities, and recommendations."}
            ],
            temperature=0.3,
            max_tokens=600,
        )
        
        market_insights = completion.choices[0].message.content
        
        return jsonify({
            "market_data": market_analytics,
            "ai_analysis": market_insights,
            "properties_count": len(properties),
            "leads_count": len(leads),
            "active_automations": len([a for a in automations if a["status"] == "active"])
        })
        
    except Exception as e:
        return jsonify({
            "market_data": market_analytics,
            "error": f"AI analysis failed: {str(e)}",
            "properties_count": len(properties),
            "leads_count": len(leads),
            "active_automations": len([a for a in automations if a["status"] == "active"])
        })


@app.route("/api/intelligent-recommendations", methods=["POST"])
def intelligent_recommendations():
    """Get AI-powered recommendations for leads and properties"""
    data = request.get_json()
    recommendation_type = data.get("type", "lead_property_match")
    
    try:
        if recommendation_type == "lead_property_match":
            # Enhanced lead-property matching with AI insights
            matches = []
            for lead in leads[:10]:  # Increased to 10 leads
                lead_score = calculate_lead_score(lead)
                if lead_score >= 50:  # Lowered threshold for more matches
                    suitable_properties = []
                    for prop in properties[:15]:  # Increased to 15 properties
                        if prop["status"] == "available":
                            match_score = 0
                            match_reasons = []
                            
                            # Location match (enhanced)
                            if lead.get("location") and prop.get("location"):
                                lead_loc = lead["location"].lower()
                                prop_loc = prop["location"].lower()
                                if lead_loc in prop_loc or prop_loc in lead_loc:
                                    match_score += 25
                                    match_reasons.append("Perfect location match")
                                elif any(word in prop_loc for word in lead_loc.split()):
                                    match_score += 15
                                    match_reasons.append("Partial location match")
                            
                            # Budget match (enhanced with flexibility)
                            if lead.get("budget") and prop.get("price"):
                                try:
                                    lead_budget = float(re.sub(r'[^\d.]','', lead["budget"]))
                                    prop_price = float(re.sub(r'[^\d.]','', prop["price"]))
                                    
                                    if lead_budget >= prop_price:
                                        match_score += 35
                                        match_reasons.append("Within budget")
                                    elif lead_budget >= prop_price * 0.85:  # 15% flexibility
                                        match_score += 25
                                        match_reasons.append("Slightly above budget but negotiable")
                                    elif lead_budget >= prop_price * 0.7:  # 30% flexibility
                                        match_score += 10
                                        match_reasons.append("Above budget but worth consideration")
                                except:
                                    pass
                            
                            # Property type match (enhanced)
                            if lead.get("property_type") and prop.get("type"):
                                lead_type = lead["property_type"].lower()
                                prop_type = prop["type"].lower()
                                if lead_type == prop_type:
                                    match_score += 25
                                    match_reasons.append("Exact property type match")
                                elif (lead_type in ["house", "villa"] and prop_type in ["house", "villa"]) or \
                                     (lead_type in ["apartment", "condo"] and prop_type in ["apartment", "condo"]):
                                    match_score += 20
                                    match_reasons.append("Similar property type")
                            
                            # Size match (new factor)
                            if lead.get("size_preference") and prop.get("area"):
                                try:
                                    pref_size = float(re.sub(r'[^\d.]','', lead["size_preference"]))
                                    prop_area = float(re.sub(r'[^\d.]','', prop["area"]))
                                    size_diff = abs(pref_size - prop_area) / pref_size
                                    if size_diff <= 0.2:  # Within 20%
                                        match_score += 15
                                        match_reasons.append("Ideal size match")
                                except:
                                    pass
                            
                            if match_score >= 45:  # Good match threshold
                                suitable_properties.append({
                                    "property_id": prop["id"],
                                    "property_title": prop["title"],
                                    "property_price": prop["price"],
                                    "property_location": prop["location"],
                                    "match_score": match_score,
                                    "reasons": match_reasons,
                                    "confidence": "High" if match_score >= 70 else "Medium" if match_score >= 55 else "Low"
                                })
                    
                    if suitable_properties:
                        # Sort by match score
                        suitable_properties.sort(key=lambda x: x["match_score"], reverse=True)
                        matches.append({
                            "lead_id": lead["id"],
                            "lead_name": lead["name"],
                            "lead_score": lead_score,
                            "lead_budget": lead.get("budget", "Not specified"),
                            "lead_location": lead.get("location", "Not specified"),
                            "lead_property_type": lead.get("property_type", "Not specified"),
                            "suitable_properties": suitable_properties[:3]  # Top 3 matches
                        })
            
            # Generate AI insights for top matches
            if matches:
                try:
                    completion = client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=[
                            {"role": "system", "content": "You are a real estate matchmaking expert. Analyze lead-property matches and provide strategic insights."},
                            {"role": "user", "content": f"Analyze these lead-property matches: {json.dumps(matches[:3])}. Provide insights on why these are good matches and suggest next steps for engagement."}
                        ],
                        temperature=0.3,
                        max_tokens=600,
                    )
                    ai_insights = completion.choices[0].message.content
                except:
                    ai_insights = "AI analysis temporarily unavailable"
            else:
                ai_insights = "No suitable matches found. Consider expanding search criteria or following up with leads for more details."
            
            return jsonify({
                "recommendations": matches,
                "ai_insights": ai_insights,
                "total_matches": len(matches),
                "total_leads_analyzed": len([l for l in leads if calculate_lead_score(l) >= 50])
            })
            
        elif recommendation_type == "pricing_strategy":
            # Enhanced pricing recommendations with market analysis
            recommendations = []
            for prop in properties[:8]:
                if prop["status"] == "available":
                    valuation = analyze_property_market_value(prop)
                    current_price = float(re.sub(r'[^\d.]','', prop.get("price", "0")))
                    suggested_price = valuation["estimated_value"]
                    
                    price_diff = ((suggested_price - current_price) / current_price) * 100 if current_price > 0 else 0
                    
                    # Generate market positioning
                    market_position = "Optimal"
                    if price_diff > 10:
                        market_position = "Significantly underpriced"
                    elif price_diff > 5:
                        market_position = "Slightly underpriced"
                    elif price_diff < -10:
                        market_position = "Significantly overpriced"
                    elif price_diff < -5:
                        market_position = "Slightly overpriced"
                    
                    recommendations.append({
                        "property_id": prop["id"],
                        "property_title": prop["title"],
                        "property_location": prop.get("location", "Unknown"),
                        "current_price": current_price,
                        "suggested_price": suggested_price,
                        "price_difference_percentage": round(price_diff, 2),
                        "market_position": market_position,
                        "confidence_score": valuation["confidence_score"],
                        "recommended_action": "Increase price immediately" if price_diff > 10 else 
                                              "Consider gradual price increase" if price_diff > 5 else
                                              "Maintain current price" if -5 <= price_diff <= 5 else
                                              "Consider price reduction" if price_diff < -10 else
                                              "Monitor market response"
                    })
            
            # Sort by price difference (most underpriced first)
            recommendations.sort(key=lambda x: x["price_difference_percentage"], reverse=True)
            
            return jsonify({
                "pricing_recommendations": recommendations,
                "market_summary": {
                    "total_properties_analyzed": len(recommendations),
                    "underpriced_properties": len([r for r in recommendations if r["price_difference_percentage"] > 5]),
                    "overpriced_properties": len([r for r in recommendations if r["price_difference_percentage"] < -5]),
                    "optimally_priced_properties": len([r for r in recommendations if -5 <= r["price_difference_percentage"] <= 5])
                }
            })
            
        elif recommendation_type == "market_opportunities":
            # Identify market opportunities
            opportunities = []
            
            # High-value lead opportunities
            high_value_leads = [lead for lead in leads if calculate_lead_score(lead) >= 80]
            if high_value_leads:
                opportunities.append({
                    "type": "high_value_leads",
                    "title": "High-Value Lead Engagement",
                    "description": f"{len(high_value_leads)} leads with excellent conversion potential",
                    "priority": "High",
                    "estimated_value": f"${len(high_value_leads) * 500000:,.0f}",  # Assume $500k average
                    "action_items": [
                        "Schedule immediate follow-up calls",
                        "Prepare premium property presentations",
                        "Offer personalized consultation sessions"
                    ]
                })
            
            # Underpriced property opportunities
            underpriced = []
            for prop in properties[:10]:
                if prop["status"] == "available":
                    valuation = analyze_property_market_value(prop)
                    current_price = float(re.sub(r'[^\d.]','', prop.get("price", "0")))
                    if valuation["estimated_value"] > current_price * 1.1:  # 10%+ underpriced
                        underpriced.append(prop)
            
            if underpriced:
                opportunities.append({
                    "type": "underpriced_properties",
                    "title": "Underpriced Property Listings",
                    "description": f"{len(underpriced)} properties priced below market value",
                    "priority": "Medium",
                    "estimated_value": f"${len(underpriced) * 50000:,.0f}",  # Assume $50k upside each
                    "action_items": [
                        "Review pricing strategy",
                        "Consider price increases",
                        "Market to qualified buyers quickly"
                    ]
                })
            
            # Market trend opportunities
            if market_analytics["market_trend"] == "rising":
                opportunities.append({
                    "type": "market_trend",
                    "title": "Rising Market Trend",
                    "description": "Market conditions favor sellers - consider premium pricing",
                    "priority": "High",
                    "estimated_value": "15-25% premium potential",
                    "action_items": [
                        "Accelerate property listings",
                        "Implement premium pricing strategies",
                        "Focus on seller representation"
                    ]
                })
            
            return jsonify({
                "market_opportunities": opportunities,
                "total_opportunities": len(opportunities),
                "total_estimated_value": f"${sum(len([l for l in leads if calculate_lead_score(l) >= 80]) * 500000 + len(underpriced) * 50000):,.0f}"
            })
            
        else:
            return jsonify({"error": "Invalid recommendation type"}), 400
            
    except Exception as e:
        return jsonify({"error": f"Recommendation generation failed: {str(e)}"}), 500


def execute_lead_nurturing(automation):
    """Execute lead nurturing automation"""
    qualified_leads = [lead for lead in leads if lead["status"] == "qualified"]
    
    if not qualified_leads:
        return {"message": "No qualified leads found for nurturing"}
    
    nurturing_actions = []
    for lead in qualified_leads[:5]:  # Limit to 5 leads
        action = {
            "lead_id": lead["id"],
            "action": "Send personalized follow-up",
            "status": "pending"
        }
        nurturing_actions.append(action)
    
    return {
        "message": f"Lead nurturing automation executed for {len(nurturing_actions)} leads",
        "actions": nurturing_actions
    }


def execute_property_marketing(automation):
    """Execute property marketing automation"""
    available_properties = [p for p in properties if p["status"] == "available"]
    
    if not available_properties:
        return {"message": "No available properties for marketing"}
    
    marketing_actions = []
    for prop in available_properties[:3]:  # Limit to 3 properties
        action = {
            "property_id": prop["id"],
            "action": "Create marketing campaign",
            "status": "pending"
        }
        marketing_actions.append(action)
    
    return {
        "message": f"Property marketing automation executed for {len(marketing_actions)} properties",
        "actions": marketing_actions
    }


def execute_follow_up(automation):
    """Execute follow-up automation"""
    recent_leads = [lead for lead in leads if lead["status"] == "new"]
    
    if not recent_leads:
        return {"message": "No new leads for follow-up"}
    
    follow_up_actions = []
    for lead in recent_leads[:5]:  # Limit to 5 leads
        action = {
            "lead_id": lead["id"],
            "action": "Schedule follow-up call",
            "status": "pending"
        }
        follow_up_actions.append(action)
    
    return {
        "message": f"Follow-up automation executed for {len(follow_up_actions)} leads",
        "actions": follow_up_actions
    }


def calculate_lead_score(lead):
    """Calculate intelligent lead score based on multiple factors"""
    score = 50  # Base score
    
    # Budget factor (0-20 points)
    if lead.get("budget"):
        try:
            budget = float(re.sub(r'[^\d.]', '', lead["budget"]))
            if budget > 1000000:  # High budget
                score += 20
            elif budget > 500000:  # Medium budget
                score += 15
            elif budget > 200000:  # Standard budget
                score += 10
            else:  # Low budget
                score += 5
        except:
            pass
    
    # Property type factor (0-10 points)
    if lead.get("property_type"):
        property_scores = {
            "luxury": 10, "villa": 10, "commercial": 8,
            "apartment": 6, "house": 8, "condo": 6
        }
        score += property_scores.get(lead["property_type"].lower(), 5)
    
    # Location factor (0-10 points)
    if lead.get("location"):
        location = lead["location"].lower()
        hot_locations = [loc.lower() for loc in market_analytics["hot_locations"]]
        if any(hot in location for hot in hot_locations):
            score += 10
        else:
            score += 5
    
    # Contact completeness (0-10 points)
    contact_fields = ["email", "phone", "name"]
    complete_fields = sum(1 for field in contact_fields if lead.get(field))
    score += (complete_fields * 3.33)  # Up to 10 points
    
    return min(100, int(score))  # Cap at 100


def analyze_property_market_value(property_data):
    """Analyze property market value using AI and market data"""
    try:
        # Base calculation
        base_price = market_analytics["average_property_price"]
        price_per_sqft = market_analytics["price_per_sqft"]
        
        # Size adjustment
        if property_data.get("area"):
            try:
                area = float(re.sub(r'[^\d.]', '', property_data["area"]))
                calculated_value = area * price_per_sqft
            except:
                calculated_value = base_price
        else:
            calculated_value = base_price
        
        # Property type multiplier
        type_multipliers = {
            "luxury": 1.5, "villa": 1.3, "commercial": 1.4,
            "apartment": 1.0, "house": 1.2, "condo": 0.9
        }
        if property_data.get("type"):
            multiplier = type_multipliers.get(property_data["type"].lower(), 1.0)
            calculated_value *= multiplier
        
        # Location adjustment
        if property_data.get("location"):
            location = property_data["location"].lower()
            hot_locations = [loc.lower() for loc in market_analytics["hot_locations"]]
            if any(hot in location for hot in hot_locations):
                calculated_value *= 1.2  # 20% premium for hot locations
        
        return {
            "estimated_value": int(calculated_value),
            "price_per_sqft": price_per_sqft,
            "market_trend": market_analytics["market_trend"],
            "confidence_score": 85  # AI confidence in estimate
        }
    except:
        return {
            "estimated_value": base_price,
            "price_per_sqft": price_per_sqft,
            "market_trend": "unknown",
            "confidence_score": 60
        }


# Advanced Automation Management
@app.route("/api/automation/triggers", methods=["GET", "POST"])
def manage_triggers():
    """Manage automation triggers"""
    if request.method == "GET":
        return jsonify({"triggers": triggers})
    
    elif request.method == "POST":
        data = request.get_json()
        trigger_type = data.get("type", "")
        conditions = data.get("conditions", {})
        actions = data.get("actions", [])
        
        if not trigger_type or not actions:
            return jsonify({"error": "Trigger type and actions are required"}), 400
        
        trigger = {
            "id": len(triggers) + 1,
            "type": trigger_type,
            "name": data.get("name", f"Trigger {len(triggers) + 1}"),
            "conditions": conditions,
            "actions": actions,
            "status": data.get("status", "active"),
            "created_at": datetime.datetime.now().isoformat(),
            "last_triggered": None,
            "trigger_count": 0
        }
        
        triggers.append(trigger)
        return jsonify({"message": "Trigger created successfully", "trigger": trigger})


@app.route("/api/automation/evaluate-triggers", methods=["POST"])
def evaluate_triggers():
    """Evaluate and execute automation triggers"""
    executed_actions = []
    
    for trigger in triggers:
        if trigger["status"] != "active":
            continue
            
        conditions_met = True
        conditions = trigger["conditions"]
        
        # Evaluate lead-based conditions
        if "lead_score_threshold" in conditions:
            threshold = conditions["lead_score_threshold"]
            qualified_leads = [lead for lead in leads if calculate_lead_score(lead) >= threshold]
            if len(qualified_leads) < conditions.get("min_leads", 1):
                conditions_met = False
        
        # Evaluate property-based conditions
        if "property_status" in conditions:
            status = conditions["property_status"]
            matching_properties = [p for p in properties if p["status"] == status]
            if len(matching_properties) < conditions.get("min_properties", 1):
                conditions_met = False
        
        # Evaluate market conditions
        if "market_trend" in conditions:
            if market_analytics["market_trend"] != conditions["market_trend"]:
                conditions_met = False
        
        # Execute actions if conditions are met
        if conditions_met:
            for action in trigger["actions"]:
                action_result = execute_trigger_action(action, trigger)
                executed_actions.append({
                    "trigger_id": trigger["id"],
                    "trigger_name": trigger["name"],
                    "action": action,
                    "result": action_result
                })
            
            # Update trigger statistics
            trigger["last_triggered"] = datetime.datetime.now().isoformat()
            trigger["trigger_count"] += 1
    
    return jsonify({
        "executed_actions": executed_actions,
        "triggers_evaluated": len(triggers),
        "actions_executed": len(executed_actions)
    })


def execute_trigger_action(action, trigger):
    """Execute a specific trigger action"""
    action_type = action.get("type", "")
    
    if action_type == "send_notification":
        return {
            "status": "success",
            "message": f"Notification sent: {action.get('message', 'Trigger activated')}",
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    elif action_type == "create_task":
        return {
            "status": "success",
            "message": f"Task created: {action.get('task_description', 'Automated task')}",
            "priority": action.get("priority", "medium"),
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    elif action_type == "update_lead_status":
        lead_id = action.get("lead_id")
        new_status = action.get("new_status")
        if lead_id:
            lead = next((l for l in leads if l["id"] == lead_id), None)
            if lead:
                lead["status"] = new_status
                return {
                    "status": "success",
                    "message": f"Lead {lead_id} status updated to {new_status}",
                    "timestamp": datetime.datetime.now().isoformat()
                }
        
        return {
            "status": "error",
            "message": "Lead not found or invalid action parameters",
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    elif action_type == "generate_report":
        return {
            "status": "success",
            "message": f"Report generated: {action.get('report_type', 'Automated report')}",
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    else:
        return {
            "status": "error",
            "message": f"Unknown action type: {action_type}",
            "timestamp": datetime.datetime.now().isoformat()
        }


@app.route("/api/predictive-analytics", methods=["GET"])
def predictive_analytics():
    """Get predictive analytics for lead conversion and market trends"""
    try:
        # Calculate lead conversion predictions
        conversion_predictions = []
        for lead in leads[:10]:
            score = calculate_lead_score(lead)
            
            # Predict conversion probability based on score and historical patterns
            if score >= 80:
                conversion_probability = 0.85
                predicted_timeline = "1-2 weeks"
                recommended_action = "Immediate engagement with premium properties"
            elif score >= 60:
                conversion_probability = 0.65
                predicted_timeline = "2-4 weeks"
                recommended_action = "Regular follow-up with suitable properties"
            elif score >= 40:
                conversion_probability = 0.35
                predicted_timeline = "1-3 months"
                recommended_action = "Nurture with educational content and market updates"
            else:
                conversion_probability = 0.15
                predicted_timeline = "3+ months"
                recommended_action = "Long-term nurturing campaign"
            
            conversion_predictions.append({
                "lead_id": lead["id"],
                "lead_name": lead["name"],
                "lead_score": score,
                "conversion_probability": round(conversion_probability * 100, 1),
                "predicted_timeline": predicted_timeline,
                "recommended_action": recommended_action,
                "confidence_level": "High" if score >= 70 else "Medium" if score >= 50 else "Low"
            })
        
        # Market trend predictions
        try:
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a real estate market forecasting expert. Provide market predictions based on current data."},
                    {"role": "user", "content": f"Based on {len(leads)} leads, {len(properties)} properties, and market trend '{market_analytics['market_trend']}', provide 30-60-90 day market predictions and recommendations."}
                ],
                temperature=0.3,
                max_tokens=800,
            )
            market_predictions = completion.choices[0].message.content
        except:
            market_predictions = "AI market analysis temporarily unavailable"
        
        return jsonify({
            "conversion_predictions": conversion_predictions,
            "market_predictions": market_predictions,
            "total_leads_analyzed": len(conversion_predictions),
            "average_conversion_probability": round(sum(p["conversion_probability"] for p in conversion_predictions) / len(conversion_predictions), 1) if conversion_predictions else 0,
            "market_summary": {
                "current_trend": market_analytics["market_trend"],
                "hot_locations": market_analytics["hot_locations"],
                "average_property_price": market_analytics["average_property_price"],
                "active_automations": len([a for a in automations if a["status"] == "active"]),
                "total_triggers": len(triggers)
            }
        })
        
    except Exception as e:
        return jsonify({"error": f"Predictive analytics failed: {str(e)}"}), 500


@app.route("/api/advanced-reporting", methods=["GET"])
def advanced_reporting():
    """Generate comprehensive business intelligence reports"""
    try:
        # Lead analysis
        lead_grades = {"A": 0, "B": 0, "C": 0, "D": 0}
        total_lead_value = 0
        for lead in leads:
            score = calculate_lead_score(lead)
            grade = "A" if score >= 80 else "B" if score >= 60 else "C" if score >= 40 else "D"
            lead_grades[grade] += 1
            
            # Estimate lead value
            try:
                if lead.get("budget"):
                    budget = float(re.sub(r'[^\d.]','', lead["budget"]))
                    total_lead_value += budget
            except:
                pass
        
        # Property analysis
        property_status = {}
        total_property_value = 0
        for prop in properties:
            status = prop.get("status", "available")
            property_status[status] = property_status.get(status, 0) + 1
            
            try:
                if prop.get("price"):
                    price = float(re.sub(r'[^\d.]','', prop["price"]))
                    total_property_value += price
            except:
                pass
        
        # Automation performance
        total_automations = len(automations)
        active_automations = len([a for a in automations if a["status"] == "active"])
        
        # Trigger performance
        total_triggers_count = len(triggers)
        active_triggers = len([t for t in triggers if t["status"] == "active"])
        total_trigger_activations = sum(t.get("trigger_count", 0) for t in triggers)
        
        # Generate executive summary with AI
        try:
            report_data = {
                "total_leads": len(leads),
                "lead_grades": lead_grades,
                "total_properties": len(properties),
                "property_status": property_status,
                "total_automations": total_automations,
                "active_automations": active_automations,
                "total_triggers": total_triggers_count,
                "active_triggers": active_triggers
            }
            
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a real estate business intelligence expert. Create executive summaries and strategic recommendations."},
                    {"role": "user", "content": f"Create an executive summary for this real estate business data: {json.dumps(report_data)}. Include key insights and strategic recommendations."}
                ],
                temperature=0.3,
                max_tokens=1000,
            )
            executive_summary = completion.choices[0].message.content
        except:
            executive_summary = "Executive summary generation temporarily unavailable"
        
        return jsonify({
            "executive_summary": executive_summary,
            "detailed_metrics": {
                "leads": {
                    "total": len(leads),
                    "grade_distribution": lead_grades,
                    "high_quality_leads": lead_grades["A"] + lead_grades["B"],
                    "estimated_total_value": f"${total_lead_value:,.0f}" if total_lead_value > 0 else "Unknown"
                },
                "properties": {
                    "total": len(properties),
                    "status_distribution": property_status,
                    "available_properties": property_status.get("available", 0),
                    "estimated_total_value": f"${total_property_value:,.0f}" if total_property_value > 0 else "Unknown"
                },
                "automations": {
                    "total_created": total_automations,
                    "currently_active": active_automations,
                    "activation_rate": round((active_automations / total_automations * 100), 1) if total_automations > 0 else 0
                },
                "triggers": {
                    "total_created": total_triggers_count,
                    "currently_active": active_triggers,
                    "total_activations": total_trigger_activations,
                    "average_activations_per_trigger": round(total_trigger_activations / total_triggers_count, 1) if total_triggers_count > 0 else 0
                }
            },
            "performance_indicators": {
                "lead_quality_score": round((lead_grades["A"] + lead_grades["B"]) / len(leads) * 100, 1) if leads else 0,
                "automation_efficiency": round(active_automations / total_automations * 100, 1) if total_automations > 0 else 0,
                "trigger_effectiveness": round(total_trigger_activations / total_triggers_count, 1) if total_triggers_count > 0 else 0
            }
        })
        
    except Exception as e:
        return jsonify({"error": f"Advanced reporting failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
