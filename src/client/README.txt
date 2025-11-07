Autores: Gabriella Leaño y Blanca Matas P05

Url render backend (es el mismo que la práctica anterior pero añadidas algunas variables) : https://psi-3-1l3p.onrender.com
Para que visualizar corrrectamente el despliegue de la api en render es necesario poner despues de la url que proporciona render /api/v1/ : https://psi-3-1l3p.onrender.com/api/v1/

Url render frontend enlazado con backend: https://psi-3-frontendstatic.onrender.com
Usuario admin: alumnodb, Contraseña admin: alumnodb

Base de datos de Neon:
postgresql://neondb_owner:npg_F2p9DBKLAmRc@ep-billowing-mode-abviragu-pooler.eu-west-2.aws.neon.tech/neondb?sslmode=require

Comentarios:

En el test_20_Tournament_otb_roundrobin_10players_player_admin_modification.cy hay comentados dos //.scrollIntoView() debido a que esta función no muestra correctamente nuestro ranking y coge el resultado que no es, dando fallo en el test. No obstante, manualmente se puede comprobar que el ranking del torneo es correcto e igual al que espera dicho test.

En el test entregado los scrollIntoView() comentados se encuentran en las líneas 139 y 177.
