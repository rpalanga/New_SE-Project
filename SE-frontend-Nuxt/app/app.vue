<template>
  <div>
    <!-- Annuncia il cambio pagina ai lettori di schermo (accessibilità): si tiene -->
    <NuxtRouteAnnouncer />
    <!-- Prova della palette: lo sostituiremo con layout e pagine -->
    <main class="mx-auto max-w-3xl p-8">
      <h1 class="text-4xl text-oliva">Saponari Eventi</h1>
      <p class="mt-2">Testo in inchiostro su sfondo avorio.</p>

      <div class="mt-6 rounded-lg border border-bordo bg-carta p-6">
        <span class="rounded bg-sabbia px-2 py-1 text-sm">Tag sabbia</span>
        <button class="mt-4 block rounded bg-oliva px-4 py-2 text-white hover:bg-oliva-chiaro">
          Bottone oliva
        </button>
      </div>
    </main>

    
  </div>
</template>
