const profileForm=document.getElementById("profile-form");
const profileStatus=document.getElementById("profile-status");
const requiredProfile=document.body.dataset.requiredProfile==="true";

let profileLanguage=(localStorage.getItem("qoot_language")||localStorage.getItem("nutribot_language"))==="en"?"en":"ar";

function applyProfileLanguage(){
    document.documentElement.lang=profileLanguage;
    document.documentElement.dir=profileLanguage==="ar"?"rtl":"ltr";

    document.querySelectorAll("[data-ar][data-en]").forEach(el=>{
        const value=el.dataset[profileLanguage];
        if(value!==undefined)el.innerHTML=value;
    });

    document.getElementById("profile-language-toggle").textContent=profileLanguage==="ar"?"EN":"عربي";
}

async function loadProfile(){
    const response=await fetch("/api/profile");
    if(!response.ok)return;

    const {profile}=await response.json();

    document.getElementById("profile-age").value=profile.age??"";
    document.getElementById("profile-gender").value=profile.gender||"";
    document.getElementById("profile-height").value=profile.height_cm??"";
    document.getElementById("profile-weight").value=profile.weight_kg??"";
    document.getElementById("profile-goal").value=profile.goal||"";
    document.getElementById("profile-conditions").value=profile.conditions||"";
    document.getElementById("profile-allergies").value=profile.allergies||"";
    document.getElementById("profile-medications").value=profile.medications||"";
    document.getElementById("profile-preferences").value=profile.dietary_preferences||"";
}

profileForm.addEventListener("submit",async event=>{
    event.preventDefault();

    const button=document.getElementById("save-profile-button");
    button.disabled=true;

    profileStatus.textContent=profileLanguage==="ar"?"جارٍ حفظ بياناتك...":"Saving your details...";

    const payload={
        age:document.getElementById("profile-age").value,
        gender:document.getElementById("profile-gender").value,
        height_cm:document.getElementById("profile-height").value,
        weight_kg:document.getElementById("profile-weight").value,
        goal:document.getElementById("profile-goal").value,
        conditions:document.getElementById("profile-conditions").value,
        allergies:document.getElementById("profile-allergies").value,
        medications:document.getElementById("profile-medications").value,
        dietary_preferences:document.getElementById("profile-preferences").value
    };

    try{
        const response=await fetch("/api/profile",{
            method:"PUT",
            headers:{"Content-Type":"application/json"},
            body:JSON.stringify(payload)
        });

        const result=await response.json();

        if(!response.ok)throw new Error(result.error||"Save failed");

        profileStatus.textContent=profileLanguage==="ar"?"تم حفظ الملف الصحي بنجاح.":"Your health profile has been saved.";

        if(requiredProfile)window.location.href="/home";

    }catch(error){
        profileStatus.textContent=error.message;
    }finally{
        button.disabled=false;
    }
});

document.getElementById("profile-language-toggle").addEventListener("click",()=>{
    profileLanguage=profileLanguage==="ar"?"en":"ar";

    localStorage.setItem("qoot_language",profileLanguage);
    localStorage.setItem("nutribot_language",profileLanguage);

    applyProfileLanguage();
});

applyProfileLanguage();
loadProfile();