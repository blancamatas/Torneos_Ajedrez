const { defineConfig } = require('cypress');

module.exports = defineConfig({
  e2e: {
    baseUrl: "http://localhost:5173",
    env: {
      //rutas Gabs
      //python: "/home/gabriella/Informatica/Tercero/PSI/Practica3/venv/bin/python3",
      //manage: "/home/gabriella/Informatica/Tercero/PSI/Practica3/PSI-3/proyecto/server/chesstournament/manage.py",
      
      //Rutas Blanca
      python: "/home/blanca/Escritorio/tercero/psi/p3/p3_env/bin/python3",
      manage: "/home/blanca/Escritorio/tercero/psi/p3/PSI-3/proyecto/server/chesstournament/manage.py",

      username: "alumnodb",   
      password: "alumnodb"  
    },
    setupNodeEvents(on, config) {

    },
  },
});

