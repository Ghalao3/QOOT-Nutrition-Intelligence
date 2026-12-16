(()=>{
    const Speech=window.SpeechRecognition||window.webkitSpeechRecognition;
    const mic=document.getElementById('voice-mic');
    const stop=document.getElementById('voice-stop');
    const state=document.getElementById('voice-state');
    const transcript=document.getElementById('voice-transcript');

    let recognition=null;
    let conversationId=null;
    let active=false;

    let lang='ar';

    const messages={
        ar:{
            startError:'تعذر بدء المحادثة',
            responseError:'تعذر الحصول على الرد',
            preparing:'جارٍ تجهيز الرد...',
            continue:'يمكنك متابعة الحديث.',
            unsupported:'متصفحك لا يدعم التعرف على الصوت. جرّب Chrome أو Edge.',
            listening:'أستمع إليك...',
            captureError:'تعذر التقاط الصوت',
            notCaptured:'لم ألتقط كلاماً. حاول مرة أخرى.',
            ended:'انتهت المحادثة الصوتية. يمكنك العودة إلى المحادثة النصية.',
            qoot:'قُوت'
        },
        en:{
            startError:'Unable to start the conversation.',
            responseError:'Unable to get a response.',
            preparing:'Preparing your response...',
            continue:'You can continue speaking.',
            unsupported:'Your browser does not support speech recognition. Try Chrome or Edge.',
            listening:'Listening...',
            captureError:'Unable to capture audio',
            notCaptured:'I could not hear you. Please try again.',
            ended:'The voice conversation has ended. You can return to the text chat.',
            qoot:'QOOT'
        }
    };

    function getLanguage(){
        const saved=localStorage.getItem('qoot_language')||
                    localStorage.getItem('nutribot_language')||
                    'ar';

        return saved==='en'?'en':'ar';
    }

    function updateLanguage(){
        lang=getLanguage();
    }

    function t(key){
        return messages[lang][key];
    }

    updateLanguage();

    window.addEventListener('storage',e=>{
        if(e.key==='qoot_language'||e.key==='nutribot_language'){
            updateLanguage();
        }
    });

    async function ensureConversation(){
        if(conversationId)return conversationId;

        const saved=localStorage.getItem('qoot_conversation_id');

        if(saved){
            const check=await fetch(`/api/conversations/${encodeURIComponent(saved)}/messages`);

            if(check.ok){
                conversationId=saved;
                return saved;
            }
        }

        const r=await fetch('/api/conversations',{
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body:JSON.stringify({})
        });

        const d=await r.json();

        if(!r.ok)throw new Error(d.error||t('startError'));

        conversationId=d.conversation_id;

        localStorage.setItem('qoot_conversation_id',conversationId);
        localStorage.setItem('nutribot_conversation_id',conversationId);

        return conversationId;
    }

    function cleanSpeechText(value){
        return String(value||'')
            .replace(/```[\s\S]*?```/g,' ')
            .replace(/\[([^\]]+)\]\([^)]*\)/g,'$1')
            .replace(/^\s{0,3}#{1,6}\s+/gm,'')
            .replace(/\*{1,3}([^*]+)\*{1,3}/g,'$1')
            .replace(/\*{1,3}/g,'')
            .replace(/_{1,3}([^_]+)_{1,3}/g,'$1')
            .replace(/`+/g,'')
            .replace(/^\s*[-•]\s+/gm,'')
            .replace(/\s{2,}/g,' ')
            .trim();
    }

    async function send(text){
        updateLanguage();

        state.textContent=t('preparing');

        try{
            const id=await ensureConversation();

            const currentLang=lang;

            const r=await fetch('/api/chat',{
                method:'POST',
                headers:{'Content-Type':'application/json'},
                body:JSON.stringify({
                    conversation_id:id,
                    message:text,
                    language:currentLang
                })
            });

            const d=await r.json();

            if(!r.ok)throw new Error(d.error||t('responseError'));

            transcript.textContent+=`\n\n${t('qoot')}: ${d.response}`;

            if('speechSynthesis'in window){
                speechSynthesis.cancel();

                const u=new SpeechSynthesisUtterance(cleanSpeechText(d.response));
                u.lang=currentLang==='en'?'en-US':'ar-SA';

                speechSynthesis.speak(u);
            }

            state.textContent=t('continue');

        }catch(e){
            state.textContent=e.message;
        }
    }

    function start(){
        updateLanguage();

        if(!Speech){
            state.textContent=t('unsupported');
            return;
        }

        if(active){
            recognition.stop();
            return;
        }

        recognition=new Speech();
        recognition.lang=lang==='en'?'en-US':'ar-SA';
        recognition.continuous=false;
        recognition.interimResults=true;

        let finalText='';

        recognition.onstart=()=>{
            active=true;
            mic.classList.add('is-listening');
            state.textContent=t('listening');
        };

        recognition.onresult=e=>{
            let interim='';

            for(let i=e.resultIndex;i<e.results.length;i++){
                const value=e.results[i][0].transcript;

                if(e.results[i].isFinal)finalText+=value;
                else interim+=value;
            }

            transcript.textContent=finalText+interim;
        };

        recognition.onerror=e=>{
            state.textContent=`${t('captureError')}: ${e.error}`;
        };

        recognition.onend=()=>{
            active=false;
            mic.classList.remove('is-listening');

            if(finalText.trim()){
                send(finalText.trim());
            }else if(state.textContent===t('listening')){
                state.textContent=t('notCaptured');
            }
        };

        recognition.start();
    }

    mic.addEventListener('click',start);

    stop.addEventListener('click',()=>{
        if(recognition&&active)recognition.stop();

        if('speechSynthesis'in window){
            speechSynthesis.cancel();
        }

        state.textContent=t('ended');
        mic.disabled=true;
    });
})();