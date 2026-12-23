<script setup>
// Pagina PRIVACY: /privacy (it) e /en/privacy (en): stesso indirizzo, niente definePageMeta.
// Testo lungo qui e non nei JSON: due blocchi, mostro quello della lingua attiva.
// locale = lingua attiva ('it' | 'en'), un ref
const { t, locale } = useI18n()

useSeoMeta({
    title: () => t('privacy.seo.title'),
    description: () => t('privacy.seo.description'),
})
</script>

<template>
    <!-- Stessa larghezza di Contatti: max-w-3xl si legge bene anche su schermi larghi -->
    <article
        class="mx-auto max-w-3xl px-4 py-10 leading-relaxed [&_a]:underline [&_h2]:mt-10 [&_h2]:text-2xl [&_h2]:text-oliva [&_li]:mt-2 [&_p]:mt-3 [&_ul]:list-disc [&_ul]:pl-6">
        <h1 class="text-4xl text-oliva md:text-5xl">{{ $t('privacy.title') }}</h1>


        <!-- ITALIANO -->
        <div v-if="locale === 'it'">
            <p class="font-semibold">Informativa sul trattamento dei dati personali ai sensi dell’art. 13 del
                Regolamento (UE) 2016/679 (GDPR)</p>

            <h2>1. Titolare del trattamento</h2>
            <p>Saponari Eventi di Piter Saponari, Via Chiatona S.N., 74016 Massafra (TA), P.IVA 03182100739. Email per
                le richieste
                sulla privacy: <a href="mailto:info@saponarieventi.it">info@saponarieventi.it</a>.</p>

            <h2>2. Quali dati raccogliamo</h2>
            <p>Quando invii una richiesta di preventivo dalla pagina Contatti raccogliamo: nome, cognome, indirizzo
                email, numero di telefono (facoltativo), data dell’evento, il testo del messaggio e i prodotti con
                le quantità che hai scelto. Non chiediamo dati particolari (per esempio sulla salute): ti invitiamo
                a non inserirli nel messaggio.</p>
            <p>Per la sicurezza del sito, i nostri server registrano dati tecnici come l’indirizzo IP e l’orario
                delle richieste.</p>

            <h2>3. Perché li usiamo e su quale base</h2>
            <ul>
                <li>Per rispondere alla tua richiesta e prepararti un preventivo. Base giuridica: misure
                    precontrattuali richieste da te (art. 6, par. 1, lett. b GDPR).</li>
                <li>Per proteggere il sito da abusi e invii automatici. Base giuridica: nostro legittimo interesse
                    alla sicurezza (art. 6, par. 1, lett. f GDPR).</li>
            </ul>
            <p>Non usiamo i tuoi dati per newsletter o pubblicità e non li vendiamo.</p>

            <h2>4. Conferimento dei dati</h2>
            <p>I campi obbligatori del modulo servono per risponderti: senza di essi non possiamo gestire la
                richiesta. Il telefono è facoltativo.</p>

            <h2>5. Chi può vedere i dati</h2>
            <p>Solo le persone autorizzate di Saponari Eventi, tramite un’area riservata protetta da password e
                verifica in due passaggi. I dati sono ospitati da fornitori che agiscono come responsabili del
                trattamento:</p>
            <ul>
                <li>Aruba S.p.A. (Italia): server del sito e posta elettronica;</li>
                <!-- Solo con il backup attivo su Backblaze in regione EU: altrimenti togliere questa riga -->
                <li>Backblaze, Inc.: copie di sicurezza cifrate, conservate in un data center nell’Unione europea;
                </li>
                <li>il tecnico incaricato della manutenzione del sito.</li>
            </ul>
            <p>I dati sono conservati nell’Unione europea. Backblaze ha sede negli Stati Uniti: se i dati vengono
                trattati
                lì, il trasferimento si basa sul Data Privacy Framework UE-USA (art. 45 GDPR).</p>

            <h2>6. Per quanto tempo</h2>
            <!-- PROVVISORIO: 24 mesi da confermare con il cliente -->
            <p>Conserviamo le richieste per 24 mesi dall’invio, poi le cancelliamo. Se la richiesta diventa un
                contratto, i dati necessari restano per il tempo previsto dalle norme fiscali e civilistiche (di
                norma 10 anni). I dati tecnici di sicurezza sono conservati per il tempo strettamente necessario.
            </p>

            <h2>7. I tuoi diritti</h2>
            <p>Puoi chiedere in qualsiasi momento di accedere ai tuoi dati, correggerli, cancellarli, limitarne il
                trattamento, riceverli in un formato leggibile (portabilità) e opporti al trattamento basato sul
                legittimo interesse (artt. 15-22 GDPR). Scrivi a <a
                    href="mailto:info@saponarieventi.it">info@saponarieventi.it</a>: ti rispondiamo entro un mese.
            </p>
            <p><strong>Diritto di opposizione:</strong> puoi opporti in qualsiasi momento al trattamento basato sul
                nostro
                legittimo interesse.</p>
            <p>Se ritieni che il trattamento violi la legge, puoi presentare reclamo al Garante per la protezione
                dei dati personali (<a href="https://www.garanteprivacy.it" target="_blank"
                    rel="noopener">garanteprivacy.it</a>).</p>
            <p>Non prendiamo decisioni automatizzate né facciamo profilazione.</p>

            <h2>8. Cookie e memoria del browser</h2>
            <p>Questo sito non usa cookie di profilazione, né strumenti di statistica o di terze parti. Per questo
                non trovi un banner dei cookie.</p>
            <p>La lista dei prodotti che aggiungi al preventivo viene salvata solo nel tuo browser (localStorage),
                così non la perdi ricaricando la pagina. Non viene inviata a noi finché non spedisci il modulo e
                puoi cancellarla svuotando il preventivo o i dati del sito dalle impostazioni del browser. L’area
                riservata usa cookie tecnici di sessione, solo per le persone autorizzate.</p>

            <h2>9. Modifiche</h2>
            <p>Potremo aggiornare questa informativa: la versione valida è sempre quella pubblicata in questa
                pagina.</p>
            <p>Ultimo aggiornamento: 22 dicembre 2026.</p>
        </div>


        <!-- ENGLISH -->
        <div v-else>
            <p class="font-semibold">Information on the processing of personal data under Article 13 of Regulation (EU)
                2016/679 (GDPR)</p>

            <h2>1. Data controller</h2>
            <p>Saponari Eventi di Piter Saponari, Via Chiatona S.N., 74016 Massafra (TA), Italy, VAT no. 03182100739.
                Email for privacy
                requests: <a href="mailto:info@saponarieventi.it">info@saponarieventi.it</a>.</p>

            <h2>2. What data we collect</h2>
            <p>When you send a quote request from the Contact page we collect: first name, last name, email address,
                phone number (optional), event date, the text of your message and the products and quantities you chose.
                We do not ask for special categories of data (for example health data): please do not include them in
                your message.</p>
            <p>For the security of the website, our servers record technical data such as your IP address and the time
                of each request.</p>

            <h2>3. Why we use it and on what legal basis</h2>
            <ul>
                <li>To answer your request and prepare a quote. Legal basis: steps taken at your request before entering
                    into a contract (Art. 6(1)(b) GDPR).</li>
                <li>To protect the website from abuse and automated submissions. Legal basis: our legitimate interest in
                    security (Art. 6(1)(f) GDPR).</li>
            </ul>
            <p>We do not use your data for newsletters or advertising, and we do not sell it.</p>

            <h2>4. Providing your data</h2>
            <p>The required fields of the form are needed to answer you: without them we cannot handle your request. The
                phone number is optional.</p>

            <h2>5. Who can see your data</h2>
            <p>Only authorised staff of Saponari Eventi, through a private area protected by a password and two-step
                verification. The data is hosted by providers acting as data processors:</p>
            <ul>
                <li>Aruba S.p.A. (Italy): website server and email;</li>
                <!-- Solo con il backup attivo su Backblaze in regione EU: altrimenti togliere questa riga -->
                <li>Backblaze, Inc.: encrypted backups, stored in a data centre in the European Union;</li>
                <li>the technician in charge of website maintenance.</li>
            </ul>
            <p>Your data is stored in the European Union. Backblaze is based in the United States: if data is processed
                there, the transfer relies on the EU-U.S. Data Privacy Framework (Art. 45 GDPR).</p>

            <h2>6. How long we keep it</h2>
            <!-- PROVVISORIO: 24 mesi da confermare con il cliente -->
            <p>We keep quote requests for 24 months after they are sent, then we delete them. If a request leads to a
                contract, the necessary data is kept for the period required by tax and civil law (usually 10 years).
                Technical security data is kept only as long as strictly necessary.</p>

            <h2>7. Your rights</h2>
            <p>At any time you can ask to access, correct or delete your data, restrict its processing, receive it in a
                machine-readable format (portability) and object to processing based on legitimate interest (Arts. 15-22
                GDPR). Write to <a href="mailto:info@saponarieventi.it">info@saponarieventi.it</a>: we will reply within
                one month.</p>
            <p><strong>Right to object:</strong> you can object at any time to processing based on our legitimate
                interest.</p>
            <p>If you believe the processing breaks the law, you can lodge a complaint with the Italian Data Protection
                Authority, the Garante per la protezione dei dati personali (<a href="https://www.garanteprivacy.it"
                    target="_blank" rel="noopener">garanteprivacy.it</a>).</p>
            <p>We do not make automated decisions or carry out profiling.</p>

            <h2>8. Cookies and browser storage</h2>
            <p>This website does not use profiling cookies, analytics or third-party tools. This is why there is no
                cookie banner.</p>
            <p>The list of products you add to your quote is saved only in your browser (localStorage), so you do not
                lose it when you reload the page. It is not sent to us until you submit the form, and you can delete it
                by emptying your quote or clearing this site’s data in your browser settings. The private area uses
                technical session cookies, only for authorised staff.</p>

            <h2>9. Changes</h2>
            <p>We may update this notice: the valid version is always the one published on this page.</p>
            <p>Last updated: 22 December 2026.</p>
        </div>
    </article>
</template>