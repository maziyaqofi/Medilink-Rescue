function showPage(id){document.querySelectorAll('.page')
    .forEach(p=>p.classList.toggle('active',p.id===id));
    document.querySelectorAll('.nav button')
    
    .forEach(b=>b.classList.toggle('active',b.dataset.page===id));
    const names={home:'Beranda',
        patient:'Dashboard Patient',
        staff:'Portal Medical Staff',
        emergency:'Emergency Page'};
    
        document.getElementById('breadcrumb')
        .textContent='Medilink Rescue / '+names[id];
        
        window.scrollTo({top:0,behavior:'smooth'})}
        
        document.querySelectorAll('.nav button')
        .forEach(b=>b.addEventListener('click',()=>showPage(b.dataset.page)));

        function makeCode(){return String(Math.floor(100000+Math.random()*900000))}

function generateCode(){document.getElementById('codeOutput')
    .textContent=makeCode();
    alert('Kode simulasi dibuat. Kode ini tidak aktif sebagai akses sungguhan.')}

    function copyCode(){let c=document
        .getElementById('codeOutput').textContent;
        if(c.includes('•')){alert('Buat kode simulasi terlebih dahulu.');
            return}
            if(navigator.clipboard)navigator.clipboard.writeText(c);
            alert('Kode simulasi disalin jika clipboard diizinkan browser.')}

            function validateAccess(){let id=document.getElementById('patientId')
                .value.trim(),code=document.getElementById('staffCode').value.trim(),out=document
                .getElementById('staffResult');
                if(!id||!code){out.innerHTML='<div class="notice">Lengkapi Patient ID dan Emergency Access Code.</div>';
                    return}
                    out.innerHTML='<div class="notice"><b>Validasi simulasi berhasil.</b><br>Contoh data pasien: Aditya Pratama • Golongan darah O+ • Alergi Amoxicillin.<br><small>Validasi keamanan dan dekripsi belum diimplementasikan.</small></div>'}
                    
                    function verifyContact(){let t=document.getElementById('verifyInput').value.trim(),out=document.getElementById('contactResult');
                        
                        if(!t){out.innerHTML='<div class="notice">Masukkan token verifikasi simulasi terlebih dahulu.</div>';return}out.innerHTML='<div class="notice"><b>Verifikasi simulasi berhasil.</b> Kontak darurat dapat menerbitkan kode.</div>';
                    
                    document.getElementById('contactIssue').style.display='block'}

                    function issueContactCode(){document.getElementById('contactCode')
                        .textContent=makeCode();alert('Emergency Access Code simulasi berhasil diterbitkan.')}
