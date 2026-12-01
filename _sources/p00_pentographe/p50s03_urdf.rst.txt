.. _urdf:

.. _visualisation_rviz:

#############################################################
 Visualisation du pentographe dans RViz
#############################################################

1. Objectif
===========

L'objectif est de visualiser le mouvement du pentographe dans RViz à partir
d'une position cible du crayon.

En publiant les coordonnées X et Y souhaitées sur le topic ``/pen_target``,
le système calcule les angles des articulations nécessaires pour atteindre
cette position et actualise la représentation 3D du mécanisme.

Contrairement à Gazebo, RViz ne réalise pas de simulation physique.
Il permet de vérifier les configurations du mécanisme à partir des positions
articulaires calculées, sans prendre en compte les masses, les efforts ou
les collisions.

Le modèle URDF (*Unified Robot Description Format*) décrit les pièces
(*links*), leurs liaisons (*joints*) et leurs modèles 3D.

2. Architecture de la visualisation
===================================

Les coordonnées X et Y sont transmises au package ``pentographe_kinematics``.
Le modèle géométrique inverse calcule les orientations absolues des quatre bras.

Le nœud ``joint_bridge`` convertit ces orientations en angles articulaires
relatifs compatibles avec le modèle URDF.

Le nœud ``robot_state_publisher`` utilise ensuite ces angles et la description
URDF pour calculer les transformations entre les repères du robot.
RViz exploite ces transformations pour actualiser la représentation 3D.

2.1. Schéma de communication
----------------------------

.. figure:: resources/img/schema_communication_rviz.svg
   :align: center
   :width: 50%

   Schéma de communication ROS 2 pour la visualisation du pentographe dans RViz.
   
2.2. Rôle des différents composants
-----------------------------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Composant
     - Fonction
   * - RQT
     - Publication de la position cible du crayon.
   * - ``joint_bridge``
     - Conversion des orientations absolues en angles articulaires relatifs.
   * - ``robot_state_publisher``
     - Calcul et publication des transformations entre les repères.
   * - RViz
     - Visualisation de la configuration du mécanisme.

2.3. Topics ROS 2 utilisés
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Topic
     - Type de message
     - Informations transmises
   * - ``/pen_target``
     - ``geometry_msgs/msg/Point``
     - Position cible du crayon en mètres.
   * - ``/pantograph_angles``
     - ``sensor_msgs/msg/JointState``
     - Orientations absolues des quatre bras en radians.
   * - ``/joint_states``
     - ``sensor_msgs/msg/JointState``
     - Angles articulaires compatibles avec l'URDF, en radians.
   * - ``/robot_description``
     - ``std_msgs/msg/String``
     - Description URDF du robot.


3. Lancement et utilisation
===========================

3.1. Compilation des packages
-----------------------------

La visualisation utilise les packages ``pentographe_description`` et
``pentographe_kinematics`` sous ROS 2 Humble.

Depuis un terminal, se placer dans le workspace ROS 2 :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws

Charger l'environnement ROS 2 Humble :

.. code-block:: bash

   source /opt/ros/humble/setup.bash

Compiler les deux packages nécessaires :

.. code-block:: bash

   colcon build --packages-select pentographe_description pentographe_kinematics --symlink-install

Charger l'environnement du workspace :

.. code-block:: bash

   source install/setup.bash

.. note::

   Adapter le chemin du dépôt Git à son emplacement sur la machine utilisée.

3.2. Lancement de la visualisation
----------------------------------

Depuis le même terminal, lancer la visualisation :

.. code-block:: bash

   ros2 launch pentographe_description visualisation_rviz.launch.py

Ce fichier launch démarre automatiquement :

- Le nœud de calcul du modèle géométrique inverse.
- Le nœud ``joint_bridge`` en mode RViz.
- Le nœud ``robot_state_publisher``.
- L'interface RViz.
- L'interface RQT.

La configuration RViz fournie dans ``config/pentographe.rviz`` est chargée
automatiquement au lancement. Les réglages sont détaillés dans la partie 4.6.

.. figure:: resources/img/rviz_visualisation.png
   :align: center
   :width: 80%

   Visualisation du pentographe dans RViz après le lancement.

3.3. Commande de la position du crayon depuis RQT
-------------------------------------------------

La position cible est transmise sur le topic ``/pen_target`` de type
``geometry_msgs/msg/Point``. Les coordonnées sont exprimées en mètres dans
le repère ``repere_pen`` défini dans l'URDF.

Depuis l'interface RQT :

#. Sélectionner le topic ``/pen_target`` dans le plugin Message Publisher.
#. Renseigner les coordonnées X et Y souhaitées.
#. Laisser la coordonnée Z à zéro.
#. Activer la publication du message.

Par exemple :

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur (m)
   * - x
     - 0.10
   * - y
     - 0.15
   * - z
     - 0.00

.. figure:: resources/img/rviz_commande_rqt.png
   :align: center
   :width: 80%

   Commande de la position du crayon depuis RQT et visualisation dans RViz.

3.4. Commande de la position du crayon depuis un terminal
---------------------------------------------------------

Ouvrir un nouveau terminal et exécuter :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws
   source /opt/ros/humble/setup.bash
   source install/setup.bash
   ros2 topic pub --once /pen_target geometry_msgs/msg/Point "{x: 0.10, y: 0.15, z: 0.0}"

.. note::

   Si RQT publie déjà une position cible en continu, désactiver cette
   publication avant d'envoyer une commande depuis le terminal.

4. Mise en place de la visualisation
====================================

Cette partie présente les étapes nécessaires pour comprendre, reproduire
et modifier la solution développée.

4.1. Organisation des fichiers
------------------------------

.. code-block:: text

   ros2_ws/src/
   ├── pentographe_description/
   │   ├── config/
   │   │   ├── pentographe.perspective
   │   │   └── pentographe.rviz
   │   ├── launch/
   │   │   └── visualisation_rviz.launch.py
   │   ├── meshes/
   │   │   ├── base.dae
   │   │   ├── link1.dae
   │   │   ├── link2.dae
   │   │   ├── link3.dae
   │   │   └── link4.dae
   │   ├── pentographe_description/
   │   │   └── joint_bridge.py
   │   ├── urdf/
   │   │   └── pentographe.urdf
   │   ├── setup.py
   │   └── package.xml
   └── pentographe_kinematics/
       ├── config/
       │   └── pentographe_creo.yaml
       └── launch/
           └── rviz_joint_state.launch.py

Les modèles 3D et le nœud de conversion des angles sont communs aux
solutions RViz et Gazebo.

4.2. Création du modèle URDF
----------------------------

Récupération du modèle CAO
~~~~~~~~~~~~~~~~~~~~~~~~~~

Nous partons du modèle 3D au format STEP conçu et réalisé par M. Olivier PICCIN.

.. figure:: resources/img/pantograph_step_model.png
   :align: center

   Modèle 3D de l'assemblage.

L'assemblage comporte cinq pièces principales :

.. list-table::
   :header-rows: 1

   * - Pièce CAO
     - Nom URDF
     - Rôle
   * - BATI_ASM
     - ``base``
     - Bâti portant les deux moteurs
   * - LINK1_ASM
     - ``link1``
     - Bras gauche
   * - LINK2_ASM
     - ``link2``
     - Avant-bras gauche
   * - LINK3_ASM
     - ``link3``
     - Avant-bras droit
   * - LINK4_ASM
     - ``link4``
     - Bras droit

Modèle complet : `maquette-5-barres_asm.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/maquette-5-barres_asm.stp>`__

Extraction des pièces au format STEP
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les pièces peuvent être extraites de l'assemblage avec FreeCAD.

#. `base.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/base.stp>`__
#. `link1.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link1.stp>`__
#. `link2.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link2.stp>`__
#. `link3.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link3.stp>`__
#. `link4.stp <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link4.stp>`__

Conversion des pièces au format COLLADA
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

La conversion peut également être réalisée avec FreeCAD. Le format COLLADA est celui retenu pour notre URDF. Conserver les positions et orientations des pièces dans le repère CAO commun.

#. `base.dae <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/base.dae>`__
#. `link1.dae <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link1.dae>`__
#. `link2.dae <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link2.dae>`__
#. `link3.dae <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link3.dae>`__
#. `link4.dae <https://github.com/yguel/informatique_industrielle_avec_ROS2/raw/rolling/doc/sphinx/source/p00_5_bars_system_pencil_holder_with_rpi_and_dynamixel/resources/cad/link4.dae>`__

Création du package
~~~~~~~~~~~~~~~~~~~

Si le package n'existe pas encore, le créer depuis le workspace :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws/src
   source /opt/ros/humble/setup.bash
   ros2 pkg create --build-type ament_python pentographe_description
   cd pentographe_description
   mkdir -p meshes urdf

Copier les cinq fichiers COLLADA dans ``meshes/`` et créer le fichier
``urdf/pentographe.urdf``. Si le dépôt contient déjà le package, ne pas le recréer.

Définition des repères et relevé des dimensions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le repère du bâti sert de référence. Le mécanisme évolue dans le plan XZ
et les axes des articulations sont parallèles à Y. Les coordonnées relevées
sur Creo dans le repère commun sont les suivantes :

.. list-table::
   :header-rows: 1

   * - Point
     - X (mm)
     - Y (mm)
     - Z (mm)
   * - Moteur gauche (MG)
     - -80
     - 80
     - 70
   * - Coude gauche (CG)
     - -80
     - 80
     - -10
   * - Moteur droit (MD)
     - 58
     - 80
     - 70
   * - Coude droit (CD)
     - 90,2
     - 80
     - -2,1

.. TODO : Ajouter le schéma des repères et des points relevés dans Creo.

Dans l'URDF, les translations sont exprimées en mètres et les rotations
en radians.

Définition des corps et des articulations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Chaque pièce est décrite par une balise ``<link>``. La balise ``<mesh>``
référence le modèle 3D. Les meshes étant exprimés dans le repère CAO commun,
il faut décaler leur origine visuelle pour la faire correspondre au repère
local de chaque pièce. Par exemple, pour ``link1``, on utilise l'opposé
des coordonnées du moteur gauche.

.. code-block:: xml
   :caption: urdf/pentographe.urdf

   <link name="link1">
     <visual>
       <origin xyz="0.080000 -0.080000 -0.070000" rpy="0 0 0"/>
       <geometry>
         <mesh filename="package://pentographe_description/meshes/link1.dae"/>
       </geometry>
     </visual>
   </link>

Les liaisons pivot sont définies par des joints de type ``revolute``.
Leur origine est exprimée dans le repère du corps parent. Pour le coude
gauche, par exemple, on calcule CG - MG, soit (0, 0, -80) mm.

.. list-table::
   :header-rows: 1

   * - Joint
     - Parent
     - Enfant
     - Origine (m)
   * - ``joint_moteur_gauche``
     - base
     - link1
     - (-0.080, 0.080, 0.070)
   * - ``joint_coude_gauche``
     - link1
     - link2
     - (0, 0, -0.080)
   * - ``joint_moteur_droit``
     - base
     - link4
     - (0.058, 0.080, 0.070)
   * - ``joint_coude_droit``
     - link4
     - link3
     - (0.0322, 0, -0.0721)

.. code-block:: xml
   :caption: urdf/pentographe.urdf

   <joint name="joint_coude_gauche" type="revolute">
     <parent link="link1"/>
     <child link="link2"/>
     <origin xyz="0 0 -0.080" rpy="0 0 0"/>
     <axis xyz="0 1 0"/>
     <limit lower="-3.14159" upper="3.14159" effort="1" velocity="1"/>
   </joint>

Les limites indiquées sont des valeurs génériques du modèle et ne
constituent pas une identification des limites réelles des moteurs.

Repère de commande du crayon
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le repère ``repere_pen`` est un repère fixe de commande, et non le repère
mobile du crayon. Il est placé au niveau du moteur gauche. La rotation
de -90 degrés autour de X permet d'exprimer les consignes dans un plan XY,
alors que le mécanisme CAO évolue dans le plan XZ.

.. code-block:: xml
   :caption: urdf/pentographe.urdf

   <link name="repere_pen"/>
   <joint name="fixation_repere_pen" type="fixed">
     <parent link="base"/>
     <child link="repere_pen"/>
     <origin xyz="-0.080 0.080 0.070" rpy="-1.57079632679 0 0"/>
   </joint>

Le support du crayon appartient à l'avant-bras gauche. Aucun corps mobile
supplémentaire représentant le crayon n'est défini dans notre URDF.

Gestion de la chaîne cinématique fermée
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

L'URDF impose une structure arborescente : chaque corps enfant possède
un seul parent. La liaison de fermeture entre ``link2`` et ``link3``
n'est donc pas déclarée. Le modèle comporte deux chaînes ouvertes :

.. code-block:: text

   base
   ├── link1
   │   └── link2
   ├── link4
   │   └── link3
   └── repere_pen

La fermeture visuelle est obtenue en calculant les quatre angles
articulaires à partir du modèle géométrique inverse. Elle n'est pas
imposée par une contrainte physique, contrairement au modèle SDF utilisé
dans :ref:`simulation_gazebo`.

.. dropdown:: Fichier URDF complet

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/urdf/pentographe.urdf
      :language: xml
      :linenos:

4.3. Configuration géométrique
------------------------------

Le modèle géométrique inverse développé dans le package
``pentographe_kinematics`` est réutilisé sans modifier son fonctionnement.
Voir la :doc:`documentation de la cinématique <p50s04_kinematics>`.

Les dimensions utilisées doivent correspondre à celles du modèle Creo
et non nécessairement à celles du mécanisme réel.

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur (mm)
   * - l0
     - 138
   * - l1
     - 80
   * - l2
     - 157
   * - l3
     - 147
   * - l4
     - 79
   * - e_par
     - -16
   * - e_perp
     - 26

Le fichier ``pentographe_creo.yaml`` contient ces paramètres. Ils sont
chargés par le fichier ``rviz_joint_state.launch.py`` du package de cinématique,
également utilisé pour Gazebo.

.. dropdown:: Configuration géométrique du modèle Creo

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_kinematics/config/pentographe_creo.yaml
      :language: yaml
      :linenos:

4.4. Création du nœud joint_bridge
----------------------------------

Principe de la conversion
~~~~~~~~~~~~~~~~~~~~~~~~~

Le modèle géométrique inverse fournit les orientations absolues des bras
sur ``/pantograph_angles``. L'URDF attend des rotations relatives à la
configuration initiale, autour des axes des articulations.

Le nœud ``joint_bridge.py`` assure cette conversion. Son paramètre ``mode``
permet de sélectionner la destination des angles calculés.

.. list-table::
   :header-rows: 1

   * - Mode
     - Informations publiées
     - Destination
   * - ``rviz``
     - Quatre angles articulaires.
     - ``/joint_states``
   * - ``gazebo``
     - Deux angles moteurs.
     - Topics de commande des moteurs.

Coordonnées et conventions des repères
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les coordonnées suivantes sont relevées dans le plan XZ du modèle Creo :

.. list-table::
   :header-rows: 1

   * - Point
     - X (mm)
     - Z (mm)
   * - MG : moteur gauche
     - -80
     - 70
   * - MD : moteur droit
     - 58
     - 70
   * - CG : coude gauche
     - -80
     - -10
   * - CD : coude droit
     - 90.2
     - -2.1
   * - P : fermeture
     - 19.834
     - -131.7

Le repère de commande utilise X et Y, avec Y orienté suivant -Z du modèle
Creo. Une orientation mathématique :math:`\theta` correspond donc à une
orientation :math:`-\theta` dans le plan XZ.

Les articulations URDF tournent autour de l'axe +Y du modèle. Une rotation
positive diminue l'orientation mesurée dans le plan XZ.

Publication des angles
~~~~~~~~~~~~~~~~~~~~~~

En mode RViz, le nœud publie un message ``JointState`` contenant les quatre
angles dans l'ordre suivant :

.. list-table::
   :header-rows: 1

   * - Nom de l'articulation URDF
     - Position
   * - ``joint_moteur_gauche``
     - :math:`q_G`
   * - ``joint_coude_gauche``
     - :math:`q_{CG}`
   * - ``joint_moteur_droit``
     - :math:`q_D`
   * - ``joint_coude_droit``
     - :math:`q_{CD}`

Les noms doivent correspondre exactement à ceux du fichier URDF.
Le message est horodaté et publié sur ``/joint_states``.

.. dropdown:: Code source complet du nœud joint_bridge

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/pentographe_description/joint_bridge.py
      :language: python
      :linenos:

4.5. Utilisation de robot_state_publisher
-----------------------------------------

Le nœud ``robot_state_publisher`` reçoit la description URDF par le paramètre
``robot_description`` et les angles articulaires sur ``/joint_states``.
Il calcule les positions et orientations des différents repères du robot
à partir de ces informations.
La description URDF est également publiée sur ``/robot_description``.

Dans le fichier launch, la description est lue depuis le fichier
``urdf/pentographe.urdf`` installé dans le répertoire partagé du package,
puis transmise au nœud. Aucun nœud supplémentaire de publication manuelle
des angles n'est nécessaire.

4.6. Configuration de RViz
--------------------------

La configuration de RViz est enregistrée dans le fichier
``config/pentographe.rviz`` du package ``pentographe_description``.
Elle est chargée automatiquement par le fichier launch.

Réglages de l'affichage
~~~~~~~~~~~~~~~~~~~~~~~

Les paramètres suivants permettent de reproduire la configuration utilisée :

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur
   * - Global Options / Fixed Frame
     - ``repere_pen``
   * - Grid / Reference Frame
     - ``base``
   * - Grid / Plane
     - XZ
   * - Grid / Cell Size
     - 1
   * - Grid / Plane Cell Count
     - 10
   * - Grid / Alpha
     - 0.5
   * - RobotModel / Description Source
     - Topic
   * - RobotModel / Description Topic
     - ``/robot_description``
   * - Axes / Reference Frame
     - ``repere_pen``
   * - Axes / Length
     - 0.05
   * - Axes / Radius
     - 0.001

Le repère global est ``repere_pen``, tandis que la grille reste définie
dans le plan XZ du repère ``base``. Si RobotModel ou Axes ne sont pas
présents, les ajouter avec le bouton Add.

Réglages de la caméra
~~~~~~~~~~~~~~~~~~~~~

Dans le panneau Views, les paramètres de la vue enregistrée sont :

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur
   * - Type
     - Orbit
   * - Target Frame
     - ``repere_pen``
   * - Distance
     - 1.11835
   * - Yaw
     - 4.7224
   * - Pitch
     - 0.434797
   * - Focal Point X
     - 0.125877
   * - Focal Point Y
     - 0.232702
   * - Focal Point Z
     - -0.0120382
   * - Near Clip Distance
     - 0.01
   * - Invert Z Axis
     - Désactivé

Les angles de la caméra sont exprimés en radians et les distances en mètres.

Sauvegarde de la configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pour modifier la vue par défaut, ajuster les réglages dans RViz puis utiliser
File > Save Config As. Enregistrer le fichier sous ``config/pentographe.rviz``
dans le package source ``pentographe_description``.

Après la sauvegarde, recompiler le package en suivant la partie 3.1 afin
que la configuration soit disponible dans le répertoire installé.
Relancer ensuite la visualisation.


4.7. Configuration de RQT
-------------------------

RQT permet de publier les coordonnées du crayon sans écrire de commande
ROS 2 dans un terminal.

Pour recréer l'interface :

#. Ouvrir le plugin Message Publisher depuis Plugins > Topics.
#. Ajouter le topic ``/pen_target`` de type ``geometry_msgs/msg/Point``.
#. Développer les champs du message et renseigner X, Y et Z.
#. Enregistrer la perspective via Perspectives > Export.

Le fichier de perspective est enregistré sous
``config/pentographe.perspective`` dans ``pentographe_description``.
Cette configuration est commune à RViz et Gazebo. Elle est chargée par
le fichier launch.

4.8. Création du fichier launch
-------------------------------

Le fichier ``visualisation_rviz.launch.py`` automatise le démarrage des
composants précédents.

Depuis le package ``pentographe_description`` :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws/src/pentographe_description
   mkdir -p launch

Le fichier est enregistré dans ``launch/visualisation_rviz.launch.py``.

Réutilisation du modèle géométrique inverse
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le launch inclut ``rviz_joint_state.launch.py`` du package de cinématique
avec ``IncludeLaunchDescription``. Cela permet de réutiliser le calcul
existant et les paramètres géométriques du modèle Creo.

Démarrage du nœud de conversion
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le paramètre ``mode`` est fixé à ``rviz`` afin de publier les quatre angles
sur ``/joint_states``.

.. code-block:: python
   :caption: visualisation_rviz.launch.py

   parameters=[{'mode': 'rviz'}]

Lancement des interfaces
~~~~~~~~~~~~~~~~~~~~~~~~

RViz est démarré avec le fichier ``pentographe.rviz`` s'il existe.
RQT est lancé avec la perspective ``pentographe.perspective`` si elle est
disponible. Dans le cas contraire, les interfaces sont ouvertes sans ces
configurations personnalisées.

Initialisation du pentographe
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Une temporisation de cinq secondes permet de laisser démarrer les nœuds
avant de publier une première position cible.

.. code-block:: python
   :caption: visualisation_rviz.launch.py (action d'initialisation)

   TimerAction(
       period=5.0,
       actions=[ExecuteProcess(cmd=[
           'ros2', 'topic', 'pub', '--once', '/pen_target',
           'geometry_msgs/msg/Point',
           '{x: 0.07, y: 0.15, z: 0.0}'
       ])]
   )

Cette temporisation est fixe : elle ne garantit pas à elle seule que tous
les nœuds sont prêts. Si nécessaire, republier la cible depuis RQT.

.. dropdown:: Code source complet du fichier visualisation_rviz.launch.py

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/launch/visualisation_rviz.launch.py
      :language: python
      :linenos:

4.9. Configuration du package
-----------------------------

Configuration de setup.py
~~~~~~~~~~~~~~~~~~~~~~~~~

Le fichier ``setup.py`` installe les ressources nécessaires dans le
répertoire partagé du package : URDF, meshes, launch et config.

.. code-block:: python
   :caption: setup.py (ressources RViz dans data_files)

   (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
   (os.path.join('share', package_name, 'meshes'), glob('meshes/*.dae')),
   (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
   (os.path.join('share', package_name, 'config'), glob('config/*')),

Le nœud ``joint_bridge`` est déclaré dans les points d'entrée :

.. code-block:: python
   :caption: setup.py

   entry_points={
       'console_scripts': [
           'joint_bridge = pentographe_description.joint_bridge:main',
       ],
   },

.. dropdown:: Code source complet de setup.py

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/setup.py
      :language: python
      :linenos:

Configuration de package.xml
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les dépendances nécessaires à la visualisation sont déclarées dans
``package.xml``, notamment :

.. code-block:: xml
   :caption: package.xml

   <exec_depend>pentographe_kinematics</exec_depend>
   <exec_depend>robot_state_publisher</exec_depend>
   <exec_depend>rviz2</exec_depend>
   <exec_depend>rqt_gui</exec_depend>
   <exec_depend>rqt_publisher</exec_depend>

Les dépendances ROS 2 nécessaires aux messages et au lancement sont
également déclarées dans le fichier complet.

.. dropdown:: Code source complet de package.xml

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/package.xml
      :language: xml
      :linenos:

Après modification de ces fichiers, recompiler le package en suivant la
procédure présentée dans la partie 3.1.
