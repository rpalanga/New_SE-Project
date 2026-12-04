<template>
  <div>
    <!-- Annuncia il cambio pagina ai lettori di schermo (accessibilità): si tiene -->
    <NuxtRouteAnnouncer />
    <!-- Mostra la pagina della rotta corrente (come <RouterView /> in Vue) -->
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </div>
</template>
