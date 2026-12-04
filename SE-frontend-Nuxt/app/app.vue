<template>
  <div>
    <!-- Annuncia il cambio pagina ai lettori di schermo (accessibilità): si tiene -->
    <NuxtRouteAnnouncer />
    <NuxtLayout>
      <!-- Mostra la pagina della rotta corrente (come <RouterView /> in Vue) -->
      <NuxtPage />
    </NuxtLayout>
  </div>
</template>
