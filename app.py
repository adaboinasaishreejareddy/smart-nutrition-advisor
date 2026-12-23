import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime, date, time

st.set_page_config(page_title="Smart Nutrition Advisor", page_icon="🥗", layout="wide")
DATA_FILE = Path(__file__).parent / "data" / "foods.csv"

@st.cache_data
def load_foods():
    return pd.read_csv(DATA_FILE)

foods = load_foods()
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#f5fbf8 0%,#f5f6ef 100%);color:#20352b}
.block-container{max-width:1220px;padding-top:1.5rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#e5f3ed,#f4f5ed);border-right:1px solid #d8e8df}
h1,h2,h3{color:#203d2d}
div[data-testid="stMetric"]{background:#fff;border:1px solid #dcebe3;padding:14px;border-radius:16px;box-shadow:0 4px 14px #24452a0b}
div.stButton>button{border-radius:12px;border:1px solid #cbdccc;font-weight:600}
div.stButton>button[kind="primary"]{background:#28784f;border-color:#28784f}
</style>
""", unsafe_allow_html=True)

if "profile" not in st.session_state:
    st.session_state.profile={"name":"","age":18,"style":"Vegetarian","cuisine":"South Indian","allergies":"","activity":"Moderate","favourites":["Idli","Cooked dal","Cooked rice","Apple"]}
if "water_log" not in st.session_state: st.session_state.water_log=[]
if "plan" not in st.session_state: st.session_state.plan=None
if "hydration_settings" not in st.session_state:
    st.session_state.hydration_settings={"reference":None,"reminders":["09:00","12:00","15:00","18:00"],"enabled":True}
p=st.session_state.profile
hs=st.session_state.hydration_settings

def filter_foods(df, style, allergy):
    x=df.copy()
    if style=="Vegetarian": x=x[x.type.isin(["Vegetarian","Vegan"])]
    elif style=="Vegan": x=x[x.type=="Vegan"]
    terms=[t.strip().lower() for t in allergy.split(",") if t.strip()]
    if terms:
        x=x[~x.allergens.fillna("").str.lower().apply(lambda v:any(t in v for t in terms))]
    return x

def meal_ideas(style, favourites):
    if style=="Vegan":
        d={"Breakfast":["Oats","Banana","Apple"],"Lunch":["Cooked rice","Cooked dal","Chickpeas"],"Snack":["Roasted chana","Apple"],"Dinner":["Cooked rice","Chickpeas","Banana"]}
    elif style=="Non-vegetarian":
        d={"Breakfast":["Idli","Boiled egg","Banana"],"Lunch":["Cooked rice","Fish curry","Apple"],"Snack":["Roasted chana","Banana"],"Dinner":["Cooked rice","Boiled egg","Chickpeas"]}
    else:
        d={"Breakfast":["Idli","Oats","Banana"],"Lunch":["Cooked rice","Cooked dal","Paneer"],"Snack":["Roasted chana","Apple"],"Dinner":["Cooked rice","Chickpeas","Paneer"]}
    for k,v in d.items(): d[k]=sorted(v,key=lambda item:(item not in favourites,v.index(item)))
    return d

def todays_log():
    return [x for x in st.session_state.water_log if x["day"]==str(date.today())]

st.sidebar.markdown("# 🥗 Smart Nutrition")
st.sidebar.caption("Personal food & wellness companion")
page=st.sidebar.radio("NAVIGATION",["01  Dashboard","02  Food Explorer","03  Smart Meal Planner","04  Hydration Center"])
st.sidebar.divider()
st.sidebar.caption("Food style"); st.sidebar.write(p["style"])
st.sidebar.caption("Cuisine"); st.sidebar.write(p["cuisine"])

if page.startswith("01"):
    st.title("Your Nutrition Dashboard")
    st.write("Your preferences, meal ideas and hydration activity in one place.")
    with st.container(border=True):
        st.subheader("👤 Personal profile")
        a,b,c=st.columns(3)
        with a:
            name=st.text_input("Name",p["name"])
            age=st.number_input("Age",5,100,int(p["age"]))
        with b:
            style=st.selectbox("Food preference",["Vegetarian","Non-vegetarian","Vegan","No preference"],index=["Vegetarian","Non-vegetarian","Vegan","No preference"].index(p["style"]))
            cuisine=st.selectbox("Favourite cuisine",["South Indian","North Indian","Mixed","Other"],index=["South Indian","North Indian","Mixed","Other"].index(p["cuisine"]))
        with c:
            activity=st.selectbox("Usual activity",["Low","Moderate","High"],index=["Low","Moderate","High"].index(p["activity"]))
            allergies=st.text_input("Allergies to avoid",p["allergies"])
        if st.button("Save profile preferences",type="primary"):
            p.update(name=name,age=age,style=style,cuisine=cuisine,activity=activity,allergies=allergies)
            st.session_state.profile=p
            st.success("Preferences saved for this session.")
    st.caption("Height and weight are not used to prescribe calorie, weight-loss or hydration targets. For minors, health and nutrition guidance should be age-appropriate.")
    total=sum(x["ml"] for x in todays_log())
    a,b,c=st.columns(3)
    a.metric("Food options",len(foods)); b.metric("Favourite foods",len(p["favourites"])); c.metric("Water logged today",f"{total} ml")
    st.info("🍽️ Open Food Explorer to select favourite foods, then use Smart Meal Planner to generate sample meal ideas.")
    st.info("💧 Open Hydration Center to log water and configure reminders.")

elif page.startswith("02"):
    st.title("Food Nutrition Explorer")
    st.write("Explore food options, choose favourites and see sample nutrition details.")
    st.info("Nutrition values are illustrative estimates. Actual values vary by recipe, brand and serving. Always check product labels and allergen information.")
    search=st.text_input("🔎 Search foods",placeholder="Try idli, oats, dal, apple...")
    available=filter_foods(foods,p["style"],p["allergies"])
    if search: available=available[available.food.str.contains(search,case=False,na=False)]
    st.subheader("Choose your favourite foods")
    all_options=filter_foods(foods,"Any",p["allergies"]).food.tolist()
    current=[v for v in p["favourites"] if v in all_options]
    selected=st.multiselect("Your favourites",all_options,default=current)
    if st.button("Save favourite foods",type="primary"):
        p["favourites"]=selected
        st.session_state.profile=p
        st.success("Favourite foods saved. The meal planner can use them.")
    st.subheader("Food library")
    st.dataframe(available[["food","type","serving","calories_kcal","protein_g","carbs_g","fat_g"]],use_container_width=True,hide_index=True)
    st.caption("Allergy filtering is a basic text filter, not a guarantee of allergen safety. Check ingredients and cross-contact details.")

elif page.startswith("03"):
    st.title("Smart Meal Planner")
    st.write("Create a sample day of meal ideas using food style, cuisine and favourite foods.")
    st.info("This rule-based academic prototype is not a medical diet plan. It does not calculate calorie limits or weight-loss targets.")
    a,b=st.columns(2)
    a.metric("Food style",p["style"]); b.metric("Cuisine",p["cuisine"])
    st.markdown("**Favourite foods:** "+(", ".join(p["favourites"]) if p["favourites"] else "None selected"))
    if st.button("✨ Generate my meal ideas",type="primary"):
        st.session_state.plan=meal_ideas(p["style"],p["favourites"])
    if st.session_state.plan:
        safe=filter_foods(foods,"Any",p["allergies"])
        for meal,items in st.session_state.plan.items():
            with st.container(border=True):
                st.subheader({"Breakfast":"🌅 Breakfast","Lunch":"☀️ Lunch","Snack":"🍎 Evening snack","Dinner":"🌙 Dinner"}[meal])
                shown=[v for v in items if v in safe.food.tolist()]
                if not shown: st.warning("No sample foods remain after the allergy filter. Review preferences or seek qualified advice.")
                cols=st.columns(max(1,len(shown)))
                for col,item in zip(cols,shown):
                    r=safe[safe.food==item].iloc[0]
                    with col:
                        st.markdown(f"**{item}**"); st.caption(f"Serving: {r['serving']}")
                        st.metric("Sample energy",f"{r['calories_kcal']} kcal")
                        st.caption(f"Protein {r['protein_g']} g · Carbs {r['carbs_g']} g · Fat {r['fat_g']} g")
    else: st.warning("Save your food preferences and favourites in Food Explorer, then generate meal ideas.")
    st.caption("Meal ideas are examples, not individualized prescriptions. For medical or specialized nutrition needs, consult a registered dietitian or healthcare professional.")

else:
    st.title("💧 Personalized Hydration Center")
    st.write("Log your water intake, view intake levels and set gentle reminders.")
    st.info("Hydration needs vary with age, activity, climate, food and health. Height and weight alone cannot determine a safe daily target. This page does not automatically prescribe one.")
    st.subheader("1. Daily intake level")
    if p["age"] < 18:
        st.warning("Because the profile age is under 18, this app will not calculate a water target. A parent/guardian or healthcare professional can provide an appropriate reference amount.")
    st.markdown("You may enter a reference amount only if it has been recommended by a qualified healthcare professional or appropriate caregiver.")
    existing=hs["reference"] if hs["reference"] else 0
    with st.form("hydration_reference"):
        ref=st.number_input("Reference amount for today (ml) — optional",min_value=0,max_value=10000,value=int(existing),step=100,
                            help="Leave at 0 if you do not have an appropriate recommended amount.")
        saved=st.form_submit_button("Save reference amount")
        if saved:
            hs["reference"]=int(ref) if ref>0 else None
            st.session_state.hydration_settings=hs
            st.success("Hydration reference updated.")
    entries=todays_log()
    total=sum(x["ml"] for x in entries)
    a,b,c=st.columns(3)
    a.metric("Water logged",f"{total:,} ml")
    b.metric("Entries today",len(entries))
    c.metric("Reference amount",f"{hs['reference']:,} ml" if hs["reference"] else "Not set")
    if hs["reference"]:
        progress=min(total/hs["reference"],1.0)
        st.progress(progress)
        st.caption(f"{total:,} ml recorded out of the optional {hs['reference']:,} ml reference. This is a tracking comparison, not a medical assessment.")
        remaining=max(hs["reference"]-total,0)
        st.metric("Difference from reference",f"{remaining:,} ml")
    else:
        st.caption("Set an appropriate reference amount to see a progress comparison. Otherwise, simply use the water log.")
    st.divider()
    st.subheader("2. Quick water logging")
    cols=st.columns(3)
    for col,amount in zip(cols,[150,250,500]):
        with col:
            if st.button(f"＋ {amount} ml",use_container_width=True):
                st.session_state.water_log.append({"day":str(date.today()),"time":datetime.now().strftime("%I:%M %p"),"ml":amount})
                st.rerun()
    with st.form("custom_water"):
        custom=st.number_input("Custom amount (ml)",1,2000,200,50)
        if st.form_submit_button("Add custom amount"):
            st.session_state.water_log.append({"day":str(date.today()),"time":datetime.now().strftime("%I:%M %p"),"ml":int(custom)})
            st.rerun()
    st.divider()
    st.subheader("3. Gentle daily reminders")
    st.write("Choose up to four times when you would like the app to remind you. These are in-app reminder prompts while the page is open; they are not phone push notifications.")
    with st.form("reminder_settings"):
        enabled=st.checkbox("Enable in-app reminders",value=hs["enabled"])
        defaults=hs["reminders"]
        reminder_times=[]
        rcols=st.columns(4)
        for i,col in enumerate(rcols):
            with col:
                raw=defaults[i] if i<len(defaults) else ["09:00","12:00","15:00","18:00"][i]
                hh,mm=map(int,raw.split(":"))
                t=st.time_input(f"Reminder {i+1}",value=time(hh,mm))
                reminder_times.append(t.strftime("%H:%M"))
        save_rem=st.form_submit_button("Save reminder schedule")
        if save_rem:
            hs["enabled"]=enabled
            hs["reminders"]=reminder_times
            st.session_state.hydration_settings=hs
            st.success("Reminder schedule saved.")
    now=datetime.now()
    due=[t for t in hs["reminders"] if now.strftime("%H:%M")[:5]>=t]
    if hs["enabled"] and due:
        last_due=due[-1]
        last_entry=max([x["time"] for x in entries],default=None)
        st.warning(f"Hydration check-in: your reminder time ({last_due}) has passed. If you are thirsty and it is appropriate for you, consider having a drink.")
    elif hs["enabled"]:
        st.success("Your in-app reminders are set for: "+", ".join(hs["reminders"]))
    st.caption("Streamlit can display reminder prompts when the app is open and reruns. It cannot reliably send scheduled push notifications when the browser is closed. True background notifications require a separate notification service and user permission.")
    st.divider()
    st.subheader("4. Today's hydration history")
    if entries:
        st.dataframe(pd.DataFrame([{"Time":x["time"],"Amount":f'{x["ml"]} ml'} for x in entries]),use_container_width=True,hide_index=True)
        st.bar_chart(pd.DataFrame({"Water (ml)":[x["ml"] for x in entries]},index=[x["time"] for x in entries]))
        if st.button("Undo latest entry"):
            st.session_state.water_log.pop()
            st.rerun()
    else:
        st.info("Your timeline is empty. Add your first water entry above.")
    st.caption("This prototype keeps logs and settings in the current app session. A database is needed for persistent history across visits.")

st.divider()
st.caption("Smart Nutrition Advisor · Academic prototype · Educational information only")
