<script setup>
// FORM DI RICHIESTA: invia POST /api/clients con i dati del cliente + i prodotti del preventivo.
// Un solo form per tutte le richieste: con il carrello vuoto items = [] (Django lo accetta).
const { t } = useI18n()
// Store del preventivo: lo leggo all'invio e lo svuoto se va tutto bene
const quote = useQuoteStore()
// La pagina viene avvisata dell'invio riuscito (per nascondere il riepilogo)
const emit = defineEmits(['sent'])

const localePath = useLocalePath()

// Campi con gli STESSI nomi di Django: così gli errori 400 (errors.client_email, ...)
// si collegano al campo giusto senza tabelle di conversione.
// È una funzione perché serve due volte: all'inizio e per svuotare il form dopo l'invio.
function emptyForm() {
  return {
    client_name: '',
    client_surname: '',
    client_email: '',
    event_date: '',
    client_cell: '',
    message: '',
    website: '', // CAMPO TRAPPOLA: un utente vero non lo vede, quindi resta vuoto
  }
}

// reactive: un oggetto con più campi, letto come form.client_name (niente .value)
const form = reactive(emptyForm())
// Errori per campo: { client_name: 'Campo obbligatorio', ... } (vuoto = nessun errore)
const errors = ref({})
// Errore generale, non legato a un campo (429, rete, prodotti non più disponibili)
const formError = ref('')
// true durante l'invio: bottone disabilitato, così non si invia due volte
const sending = ref(false)
// true dopo un invio riuscito: al posto del form compare la conferma
const sent = ref(false)

// Data di oggi in formato 'AAAA-MM-GG' (ora LOCALE), per il min dell'input e la validazione.
// La calcolo in onMounted (solo nel browser): server e browser potrebbero avere una data
// diversa (fuso orario, mezzanotte) e il valore diverso darebbe un hydration mismatch.
const today = ref('')
onMounted(() => {
  const d = new Date()
  // getMonth() parte da 0 (gennaio = 0), quindi +1; padStart aggiunge lo zero: 7 → '07'
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  today.value = `${d.getFullYear()}-${month}-${day}`
})

// Formato email "minimo": qualcosa@qualcosa.qualcosa (il controllo vero lo fa Django)
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
// STESSA regola di cell_validator in Django: numeri, spazi, trattini e un + iniziale
const CELL_RE = /^\+?[0-9\s-]+$/

// Validazione LATO CLIENT: risposta immediata, senza aspettare il server.
// Non sostituisce quella di Django (un bot può saltare il browser): la anticipa.
function validate() {
  const found = {}
  // Campi obbligatori: trim() toglie gli spazi, così "   " conta come vuoto
  for (const field of ['client_name', 'client_surname', 'client_email', 'event_date', 'message']) {
    if (!form[field].trim()) found[field] = t('contact.errors.required')
  }
  // Controllo il formato solo se il campo non è già vuoto (un solo messaggio per campo)
  if (!found.client_email && !EMAIL_RE.test(form.client_email.trim())) {
    found.client_email = t('contact.errors.email')
  }
  // Le date 'AAAA-MM-GG' si confrontano come testo: '2027-01-05' < '2027-01-10'.
  // Oggi è permesso (Django rifiuta solo le date PRIMA di oggi)
  if (!found.event_date && form.event_date < today.value) {
    found.event_date = t('contact.errors.dateFuture')
  }
  // Telefono facoltativo: lo controllo solo se è stato scritto
  if (form.client_cell.trim() && !CELL_RE.test(form.client_cell.trim())) {
    found.client_cell = t('contact.errors.cell')
  }
  errors.value = found
  // Valido = nessun errore trovato
  return Object.keys(found).length === 0
}

// Errori 400 di Django → NOSTRO messaggio tradotto (Django risponde sempre in italiano).
// Chiave = campo di Django, valore = chiave in contact.errors
const SERVER_MESSAGES = {
  client_name: 'required',
  client_surname: 'required',
  client_email: 'email',
  event_date: 'dateFuture',
  client_cell: 'cell',
  message: 'required',
}

// Sposta il focus sul primo campo con errore (chi usa la tastiera o lo screen reader
// capisce subito dove correggere). nextTick: aspetta che Vue aggiorni aria-invalid nel DOM
async function focusFirstError() {
  await nextTick()
  document.querySelector('[aria-invalid="true"]')?.focus()
}

async function submit() {
  formError.value = ''
  if (!validate()) {
    focusFirstError()
    return
  }

  sending.value = true
  try {
    // $fetch e NON useFetch: è un'AZIONE dell'utente (clic su Invia), non dati della pagina.
    // Con body = oggetto, $fetch lo trasforma da solo in JSON e mette l'header giusto.
    await $fetch('/clients', {
      baseURL: useApiBase(),
      method: 'POST',
      body: {
        ...form,
        // Django vuole solo id + quantità, non lo snapshot completo del prodotto
        items: quote.items.map((item) => ({ product: item.product.id, quantity: item.quantity })),
      },
    })
    // 201: svuoto il carrello e il form, poi mostro la conferma
    quote.clear()
    Object.assign(form, emptyForm())
    errors.value = {}
    sent.value = true
    emit('sent')
  } catch (error) {
    // Risposta 4xx/5xx o niente risposta: $fetch LANCIA un errore (FetchError).
    // error.status = codice HTTP (undefined se il server non ha risposto)
    // error.data   = corpo JSON della risposta di Django
    if (error.status === 400) {
      const serverErrors = error.data?.errors ?? {}
      const found = {}
      for (const field of Object.keys(serverErrors)) {
        if (SERVER_MESSAGES[field]) found[field] = t(`contact.errors.${SERVER_MESSAGES[field]}`)
      }
      errors.value = found
      if (serverErrors.items) {
        // Un prodotto del carrello non esiste più (eliminato dalla dashboard)
        formError.value = t('contact.errors.items')
      } else if (Object.keys(found).length === 0) {
        // Errore senza campo visibile (per esempio website compilato da un bot)
        formError.value = t('contact.errors.generic')
      }
      focusFirstError()
    } else if (error.status === 429) {
      // Più di 5 richieste al minuto (throttle di Django)
      formError.value = t('contact.errors.tooMany')
    } else {
      // Server spento, rete assente, errore 500...
      formError.value = t('contact.errors.network')
    }
  } finally {
    // finally: in ogni caso, riuscito o no, il bottone torna attivo
    sending.value = false
  }
}

// Classi comuni degli input (una sola volta, invece di ripeterle sei volte)
const inputClass =
  'mt-1 block w-full min-w-0 rounded-lg border bg-carta px-4 py-3 focus:outline-2 focus:outline-offset-1 focus:outline-oliva-chiaro'
</script>

<template>
  <div>
    <!-- Regione SEMPRE presente: role="status" annuncia il testo quando compare dentro
         (come aria-live in Nuxt 4, la regione deve esistere PRIMA del cambio) -->
    <div role="status">
      <div v-if="sent" class="rounded-2xl border border-oliva bg-carta p-8">
        <h2 class="font-serif text-3xl text-oliva">{{ $t('contact.success.title') }}</h2>
        <p class="mt-3 text-lg">{{ $t('contact.success.text') }}</p>
      </div>
    </div>

    <!-- novalidate: niente fumetti del browser, mostro io i messaggi (tradotti e sotto il campo).
         @submit.prevent: niente ricarica della pagina, chiamo submit() -->
    <form v-if="!sent" novalidate class="relative rounded-2xl border border-bordo bg-carta p-6 md:p-8"
      @submit.prevent="submit">
      <h2 class="font-serif text-3xl text-oliva">{{ $t('contact.form.title') }}</h2>

      <!-- Errore generale: role="alert" lo fa leggere subito allo screen reader -->
      <p v-if="formError" role="alert" class="mt-4 rounded-lg bg-red-50 p-4 text-red-800">
        {{ formError }}
      </p>

      <!-- Griglia: una colonna sul telefono, due da sm (nome | cognome, email | telefono) -->
      <div class="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2">
        <!-- NOME -->
        <div>
          <!-- for = id dell'input: cliccando l'etichetta si entra nel campo -->
          <label for="client_name" class="font-semibold">{{ $t('contact.form.name') }}</label>
          <input id="client_name" v-model="form.client_name" type="text" name="client_name" autocomplete="given-name"
            required :aria-invalid="errors.client_name ? 'true' : undefined"
            :aria-describedby="errors.client_name ? 'client_name-error' : undefined"
            :class="[inputClass, errors.client_name ? 'border-red-700' : 'border-bordo']">
          <!-- id collegato con aria-describedby: lo screen reader legge l'errore insieme al campo -->
          <p v-if="errors.client_name" id="client_name-error" class="mt-1 text-sm text-red-700">
            {{ errors.client_name }}
          </p>
        </div>

        <!-- COGNOME -->
        <div>
          <label for="client_surname" class="font-semibold">{{ $t('contact.form.surname') }}</label>
          <input id="client_surname" v-model="form.client_surname" type="text" name="client_surname"
            autocomplete="family-name" required :aria-invalid="errors.client_surname ? 'true' : undefined"
            :aria-describedby="errors.client_surname ? 'client_surname-error' : undefined"
            :class="[inputClass, errors.client_surname ? 'border-red-700' : 'border-bordo']">
          <p v-if="errors.client_surname" id="client_surname-error" class="mt-1 text-sm text-red-700">
            {{ errors.client_surname }}
          </p>
        </div>

        <!-- EMAIL: type="email" apre la tastiera con la @ sul telefono -->
        <div>
          <label for="client_email" class="font-semibold">{{ $t('contact.form.email') }}</label>
          <input id="client_email" v-model="form.client_email" type="email" name="client_email" autocomplete="email"
            required :aria-invalid="errors.client_email ? 'true' : undefined"
            :aria-describedby="errors.client_email ? 'client_email-error' : undefined"
            :class="[inputClass, errors.client_email ? 'border-red-700' : 'border-bordo']">
          <p v-if="errors.client_email" id="client_email-error" class="mt-1 text-sm text-red-700">
            {{ errors.client_email }}
          </p>
        </div>

        <!-- TELEFONO (facoltativo): type="tel" apre il tastierino numerico -->
        <div>
          <label for="client_cell" class="font-semibold">
            {{ $t('contact.form.cell') }}
            <span class="font-normal text-inchiostro/70">({{ $t('contact.form.optional') }})</span>
          </label>
          <input id="client_cell" v-model="form.client_cell" type="tel" name="client_cell" autocomplete="tel"
            :aria-invalid="errors.client_cell ? 'true' : undefined"
            :aria-describedby="errors.client_cell ? 'client_cell-error' : undefined"
            :class="[inputClass, errors.client_cell ? 'border-red-700' : 'border-bordo']">
          <p v-if="errors.client_cell" id="client_cell-error" class="mt-1 text-sm text-red-700">
            {{ errors.client_cell }}
          </p>
        </div>

        <!-- DATA DELL'EVENTO: min = oggi, il calendario non fa scegliere i giorni passati.
             min="" (prima del mount) = nessun limite: non dà fastidio -->
        <div>
          <label for="event_date" class="font-semibold">{{ $t('contact.form.date') }}</label>
          <input id="event_date" v-model="form.event_date" type="date" name="event_date" :min="today" required
            :aria-invalid="errors.event_date ? 'true' : undefined"
            :aria-describedby="errors.event_date ? 'event_date-error' : undefined"
            :class="[inputClass, errors.event_date ? 'border-red-700' : 'border-bordo']">
          <p v-if="errors.event_date" id="event_date-error" class="mt-1 text-sm text-red-700">
            {{ errors.event_date }}
          </p>
        </div>

        <!-- MESSAGGIO: sm:col-span-2 = occupa tutta la riga -->
        <div class="sm:col-span-2">
          <label for="message" class="font-semibold">{{ $t('contact.form.message') }}</label>
          <textarea id="message" v-model="form.message" name="message" rows="5" required
            :aria-invalid="errors.message ? 'true' : undefined"
            :aria-describedby="errors.message ? 'message-error' : undefined"
            :class="[inputClass, errors.message ? 'border-red-700' : 'border-bordo']" />
          <p v-if="errors.message" id="message-error" class="mt-1 text-sm text-red-700">
            {{ errors.message }}
          </p>
        </div>
      </div>

      <!-- HONEYPOT: fuori dallo schermo, NON display:none (alcuni bot saltano i campi nascosti).
           aria-hidden: lo screen reader lo salta; tabindex -1: il tasto Tab lo salta;
           autocomplete off: il browser non lo riempie da solo -->
      <div class="absolute -left-[9999px]" aria-hidden="true">
        <label for="website">{{ $t('contact.form.website') }}</label>
        <input id="website" v-model="form.website" type="text" name="website" tabindex="-1" autocomplete="off">
      </div>

      <!-- :disabled durante l'invio: niente doppio clic. Il testo cambia in "Invio in corso…" -->
      <button type="submit" :disabled="sending"
        class="mt-8 inline-flex min-h-12 items-center rounded-full bg-oliva px-8 font-semibold text-avorio hover:bg-inchiostro disabled:cursor-wait disabled:opacity-60">
        {{ sending ? $t('contact.form.sending') : $t('contact.form.submit') }}
      </button>
      <!-- <i18n-t> = traduzione con un tag dentro: lo slot #link prende il posto di {link}.
     scope="global": usa i testi di it.json / en.json -->
      <i18n-t keypath="contact.form.privacy" tag="p" scope="global" class="mt-4 text-sm text-inchiostro/70">
        <template #link>
          <!-- Nuova scheda: chi apre l'informativa non perde i campi già compilati -->
          <NuxtLink :to="localePath('privacy')" target="_blank" class="underline">{{ $t('contact.form.privacyLink') }}
          </NuxtLink>
        </template>
      </i18n-t>
    </form>
  </div>
</template>