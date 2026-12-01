.. _simulation_gazebo:

#########################################
 Simulation du pentographe dans Gazebo
#########################################

1. Objectif
===========

L'objectif est de simuler le fonctionnement du pentographe dans Gazebo
à partir d'une position cible du crayon.

Contrairement à RViz, Gazebo permet de prendre en compte les propriétés
physiques du mécanisme et de représenter sa chaîne cinématique fermée.

Seules les deux articulations motorisées sont commandées. Les articulations
passives évoluent sous l'effet des contraintes mécaniques du système.

Cette simulation permet d'étudier le comportement du mécanisme avant son
utilisation sur le système réel.


2. Architecture de la simulation
================================

La simulation réutilise la chaîne de commande décrite dans
:ref:`visualisation_rviz` jusqu'au nœud ``joint_bridge``.
En mode Gazebo, celui-ci transmet uniquement les deux angles moteurs
aux contrôleurs de position via ``ros_gz_bridge``. Le moteur physique
calcule le mouvement des articulations passives.


2.1. Schéma de communication
----------------------------

.. figure:: resources/img/schema_communication_gazebo.svg
   :align: center
   :width: 50%

   Schéma de communication pour la simulation du pentographe dans Gazebo.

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
     - Conversion des angles et publication des consignes des moteurs.
   * - ``ros_gz_bridge``
     - Transmission des messages ROS 2 vers Gazebo.
   * - ``JointPositionController``
     - Asservissement en position des articulations motorisées.
   * - Bullet
     - Calcul du comportement physique du mécanisme.
   * - Gazebo
     - Simulation et visualisation du pentographe.


2.3. Topics ROS 2 et Gazebo utilisés
------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Topic ROS 2
     - Type de message
     - Informations transmises
   * - ``/pen_target``
     - ``geometry_msgs/msg/Point``
     - Position cible du crayon en mètres.
   * - ``/pantograph_angles``
     - ``sensor_msgs/msg/JointState``
     - Orientations absolues des bras en radians.
   * - ``/pentographe/moteur_gauche/cmd_pos``
     - ``std_msgs/msg/Float64``
     - Consigne angulaire du moteur gauche en radians.
   * - ``/pentographe/moteur_droit/cmd_pos``
     - ``std_msgs/msg/Float64``
     - Consigne angulaire du moteur droit en radians.

Les deux topics de commande des moteurs sont transmis à Gazebo par
``ros_gz_bridge``.

Dans Gazebo, les topics portent les mêmes noms, mais utilisent le type
de message ``ignition.msgs.Double``.


3. Lancement et utilisation
===========================

3.1. Prérequis et installation de Gazebo
----------------------------------------

La simulation a été développée sous Ubuntu 22.04 avec ROS 2 Humble
et Gazebo Fortress.

Installer les outils permettant la communication entre ROS 2 et Gazebo :

.. code-block:: bash

   sudo apt update
   sudo apt install ros-humble-ros-gz

Installer également le moteur physique Bullet pour Gazebo Fortress :

.. code-block:: bash

   sudo apt install libignition-physics5-bullet

.. note::

   Gazebo Fortress utilise la commande ``ign gazebo``.
   Les versions plus récentes de Gazebo utilisent généralement
   la commande ``gz sim``.


3.2. Compilation des packages
-----------------------------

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

   Le chemin ``~/info_indus/info_indus_tutorial/`` doit être adapté
   à l'emplacement du dépôt Git sur la machine utilisée.


3.3. Lancement de la simulation
-------------------------------

Depuis le même terminal, lancer la simulation :

.. code-block:: bash

   ros2 launch pentographe_description simulation_gazebo.launch.py

Ce fichier launch permet de démarrer automatiquement :

- L'environnement Gazebo avec le moteur physique Bullet.
- L'importation du modèle SDF du pentographe.
- Le bridge de communication ROS 2 / Gazebo.
- Le nœud de calcul du modèle géométrique inverse.
- Le nœud ``joint_bridge`` en mode Gazebo.
- L'interface de commande RQT.

Attendre que le pentographe apparaisse dans la scène et que
l'interface RQT soit ouverte.

Si la simulation est en pause, cliquer sur le bouton Play
dans Gazebo avant d'envoyer une position cible.

.. figure:: resources/img/gazebo_visualisation.png
   :align: center
   :width: 80%

   Visualisation du pentographe dans Gazebo après le lancement de la simulation.


3.4. Commande de la position du crayon depuis RQT
-------------------------------------------------

La commande depuis RQT est identique à celle décrite dans
:ref:`visualisation_rviz` (partie 3.3). Publier une position cible sur
``/pen_target`` en mètres dans le repère ``repere_pen``, avec Z = 0.
Les contrôleurs déplacent progressivement les moteurs vers leurs consignes.


.. figure:: resources/img/gazebo_commande_rqt.png
   :align: center
   :width: 90%

   Commande de la position cible du crayon depuis RQT et visualisation du mouvement dans Gazebo.

3.5. Commande de la position du crayon depuis un terminal
---------------------------------------------------------

Il est également possible de commander le pentographe sans utiliser
l'interface RQT.

Ouvrir un nouveau terminal et exécuter :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws

   source /opt/ros/humble/setup.bash
   source install/setup.bash

   ros2 topic pub --once /pen_target geometry_msgs/msg/Point "{x: 0.10, y: 0.15, z: 0.0}"

.. note::

   Si RQT publie déjà une position cible en continu, désactiver
   cette publication avant d'envoyer une commande depuis le terminal.


4. Mise en place de la simulation
=================================

Cette partie présente les différentes étapes nécessaires à la création
de la simulation Gazebo.

Elle permet de comprendre, reproduire et modifier la solution développée.


4.1. Organisation des fichiers
------------------------------

La simulation utilise principalement les fichiers suivants :

.. code-block:: text

   ros2_ws/src/
   ├── pentographe_description/
   │   ├── config/
   │   │   └── pentographe.perspective
   │   ├── launch/
   │   │   └── simulation_gazebo.launch.py
   │   ├── meshes/
   │   │   ├── base.dae
   │   │   ├── link1.dae
   │   │   ├── link2.dae
   │   │   ├── link3.dae
   │   │   └── link4.dae
   │   ├── pentographe_description/
   │   │   └── joint_bridge.py
   │   ├── sdf/
   │   │   └── pentographe.sdf
   │   ├── worlds/
   │   │   └── pentographe_world.sdf
   │   ├── setup.py
   │   └── package.xml
   │
   └── pentographe_kinematics/
       ├── config/
       │   └── pentographe_creo.yaml
       └── launch/
           └── rviz_joint_state.launch.py

Les modèles 3D et le nœud de conversion des angles sont communs
aux solutions RViz et Gazebo.


4.2. Création du modèle SDF
---------------------------

Création du fichier
~~~~~~~~~~~~~~~~~~~

Depuis le package ``pentographe_description``, créer un dossier
destiné aux modèles SDF :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws/src/pentographe_description

   mkdir -p sdf

Le modèle est enregistré dans le fichier :

.. code-block:: text

   sdf/pentographe.sdf

La version 1.9 du format SDF est utilisée.


Réutilisation de la géométrie URDF
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les cinq corps, les modèles COLLADA, les décalages visuels et les quatre
liaisons pivot reprennent la géométrie décrite dans
:ref:`visualisation_rviz` (partie 4.2). Les axes de rotation sont orientés
suivant Y du modèle.

Dans le SDF, les positions et orientations sont définies par la balise
``<pose>`` (x, y, z, roll, pitch, yaw), en mètres et radians. L'attribut
``relative_to`` permet de préciser le repère de référence.

Par exemple, pour le modèle visuel du bras gauche :

.. code-block:: xml
   :caption: pentographe.sdf

   <visual name="link1_visual">
     <pose>0.08 -0.08 -0.07 0 0 0</pose>
     <geometry>
       <mesh>
         <scale>1 1 1</scale>
         <uri>../meshes/link1.dae</uri>
       </mesh>
     </geometry>
   </visual>


Fixation du bâti
~~~~~~~~~~~~~~~~

Le bâti doit rester immobile pendant la simulation.

Une liaison fixe est donc ajoutée entre le monde Gazebo et le corps
``base`` :

.. code-block:: xml
   :caption: pentographe.sdf

   <joint name="fixation_base" type="fixed">
     <pose relative_to="__model__">0 0 0 0 0 0</pose>
     <parent>world</parent>
     <child>base</child>
   </joint>


Repère de commande du crayon
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le repère fixe de commande ``repere_pen`` conserve la convention
présentée dans :ref:`visualisation_rviz` (partie 4.2). Dans le SDF,
il est défini à l'aide de balises ``<frame>`` :

.. code-block:: xml
   :caption: pentographe.sdf

   <frame name="fixation_repere_pen" attached_to="base">
     <pose>-0.08 0.08 0.07 -1.5708 0 0</pose>
   </frame>
   <frame name="repere_pen" attached_to="fixation_repere_pen"/>


Fermeture de la chaîne cinématique
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Dans RViz, les deux avant-bras sont positionnés à partir des angles
calculés par le modèle géométrique inverse. Leur fermeture est
uniquement visuelle.

Dans Gazebo, il est nécessaire de définir une liaison physique
entre les deux avant-bras.

Une cinquième liaison pivot, nommée ``joint_fermeture``, est donc
ajoutée entre ``link2`` et ``link3``.

.. figure:: resources/img/schema_chaine_fermee.svg
   :align: center
   :width: 50%

   Fermeture de la chaîne cinématique du pentographe dans Gazebo.


Calcul de la position de la liaison
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

La position de la liaison de fermeture est définie à partir
des coordonnées relevées dans Creo.

Dans le plan XZ du modèle, les coordonnées du coude droit CD
et du point de fermeture P sont :

.. list-table::
   :header-rows: 1

   * - Point
     - X (mm)
     - Z (mm)
   * - CD
     - 90.2
     - -2.1
   * - P
     - 19.834
     - -131.7

L'origine du repère de ``link3`` correspond au coude droit.

La position relative du point P est donc obtenue par soustraction
des coordonnées :

.. math::

   X_{P/CD} = 19.834 - 90.2 = -70.366\ \text{mm}

.. math::

   Z_{P/CD} = -131.7 - (-2.1) = -129.6\ \text{mm}

Après conversion en mètres :

.. math::

   \overrightarrow{CDP} =
   \begin{pmatrix}
   -0.070366 \\
   0 \\
   -0.129600
   \end{pmatrix}


Définition de la liaison dans le SDF
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: xml
   :caption: pentographe.sdf

   <joint name="joint_fermeture" type="revolute">

     <pose relative_to="link3">
       -0.070366 0 -0.129600 0 0 0
     </pose>

     <parent>link2</parent>
     <child>link3</child>

     <axis>
       <xyz>0 1 0</xyz>

       <limit>
         <lower>-3.14159</lower>
         <upper>3.14159</upper>
       </limit>

       <dynamics>
         <damping>0.01</damping>
       </dynamics>
     </axis>

   </joint>

Cette liaison permet au moteur physique de maintenir la connexion
entre les deux avant-bras pendant le mouvement.

Un coefficient d'amortissement de 0.01 est également défini
pour cette articulation.

Définition des propriétés physiques
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Contrairement à la visualisation dans RViz, la simulation Gazebo
nécessite de définir les propriétés inertielles des différents corps.

Ces propriétés sont renseignées dans la balise ``<inertial>``.


Masses des corps
^^^^^^^^^^^^^^^^

.. list-table::
   :header-rows: 1

   * - Corps
     - Masse utilisée (kg)
   * - base
     - 2
   * - link1
     - 0.1
   * - link2
     - 0.1
   * - link3
     - 0.1
   * - link4
     - 0.1


Moments d'inertie
^^^^^^^^^^^^^^^^^

Les mêmes valeurs d'inertie sont actuellement utilisées pour
les cinq corps.

.. math::

   I =
   \begin{pmatrix}
   0.001 & 0 & 0 \\
   0 & 0.001 & 0 \\
   0 & 0 & 0.001
   \end{pmatrix}
   \quad \text{kg}\cdot\text{m}^{2}

Par exemple, pour un bras :

.. code-block:: xml
   :caption: pentographe.sdf

   <inertial>
     <pose>0 0 0 0 0 0</pose>
     <mass>0.1</mass>
     <inertia>
       <ixx>0.001</ixx>
       <ixy>0</ixy>
       <ixz>0</ixz>
       <iyy>0.001</iyy>
       <iyz>0</iyz>
       <izz>0.001</izz>
     </inertia>
   </inertial>

.. warning::

   Les masses, les positions des centres de masse et les moments
   d'inertie utilisés sont des valeurs simplifiées.

   Ils ne correspondent pas à des propriétés physiques mesurées
   sur le système réel.

   Pour réaliser une étude dynamique représentative, ces valeurs
   devront être remplacées par celles obtenues à partir de la CAO
   ou de mesures expérimentales.


Limites articulaires
^^^^^^^^^^^^^^^^^^^^

Les quatre articulations principales possèdent les limites suivantes :

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur
     - Unité
   * - Position minimale
     - -3.14159
     - rad
   * - Position maximale
     - 3.14159
     - rad
   * - Effort maximal déclaré
     - 1
     - N.m
   * - Vitesse maximale déclarée
     - 1
     - rad/s

Ces valeurs constituent les limites définies dans le modèle SDF.
Elles ne représentent pas nécessairement les caractéristiques
des moteurs Dynamixel du système réel.

Le modèle actuel ne comporte pas de balises ``<collision>``.
Les interactions par contact entre les pièces ne sont donc pas
modélisées.

Commande des moteurs
~~~~~~~~~~~~~~~~~~~~

Dans le mécanisme réel, seules les deux articulations reliées
aux moteurs sont commandées.

Nous reproduisons ce principe dans Gazebo en associant un contrôleur
de position à chacune des articulations motorisées.

Le plugin utilisé est ``JointPositionController``.

Ce plugin reçoit une consigne angulaire et calcule une commande
à partir de l'écart entre la position souhaitée et la position
actuelle de l'articulation.


Configuration des contrôleurs
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Les deux contrôleurs utilisent les mêmes paramètres :

.. list-table::
   :header-rows: 1

   * - Paramètre
     - Valeur
     - Fonction
   * - ``p_gain``
     - 2.0
     - Gain proportionnel.
   * - ``i_gain``
     - 0.0
     - Gain intégral.
   * - ``d_gain``
     - 0.1
     - Gain dérivé.
   * - ``cmd_max``
     - 0.3
     - Limite supérieure de la commande.
   * - ``cmd_min``
     - -0.3
     - Limite inférieure de la commande.
   * - ``initial_position``
     - 0.0
     - Consigne angulaire initiale en radians.

Le gain intégral étant nul, les contrôleurs fonctionnent ici
comme des correcteurs PD.

Les paramètres peuvent être ajustés afin de modifier la réponse
du mécanisme, notamment sa rapidité et ses oscillations.

Les valeurs ``cmd_min`` et ``cmd_max`` limitent la sortie du
correcteur et non la position angulaire demandée.

.. dropdown:: Configuration du contrôleur du moteur gauche

   .. code-block:: xml
      :caption: pentographe.sdf

      <plugin
        filename="ignition-gazebo-joint-position-controller-system"
        name="ignition::gazebo::systems::JointPositionController">

        <joint_name>joint_moteur_gauche</joint_name>

        <topic>/pentographe/moteur_gauche/cmd_pos</topic>

        <p_gain>2.0</p_gain>
        <i_gain>0.0</i_gain>
        <d_gain>0.1</d_gain>

        <cmd_max>0.3</cmd_max>
        <cmd_min>-0.3</cmd_min>

        <initial_position>0.0</initial_position>

      </plugin>

Le contrôleur droit reprend les mêmes paramètres, avec
``joint_moteur_droit`` et le topic ``/pentographe/moteur_droit/cmd_pos``.
Les deux configurations figurent dans le fichier SDF complet ci-dessous.


Les articulations passives ne possèdent pas de contrôleurs.
Leur mouvement résulte des contraintes mécaniques du système.


.. dropdown:: Code source complet du fichier pentographe.sdf

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/sdf/pentographe.sdf
      :caption: pentographe.sdf
      :language: xml
      :linenos:


4.3. Création de l'environnement Gazebo
---------------------------------------

Choix du moteur physique
~~~~~~~~~~~~~~~~~~~~~~~~

Gazebo permet d'utiliser différents moteurs physiques pour calculer
le mouvement des corps et résoudre les contraintes mécaniques.

Lors des premiers essais avec DART, l'ajout de la liaison de fermeture
a provoqué une erreur liée à la présence de plusieurs liaisons parentes
pour un même corps.

Dans notre configuration, DART ne permettait donc pas de construire
correctement la chaîne cinématique fermée.

Nous avons choisi d'utiliser Bullet, avec lequel la fermeture du
mécanisme a pu être simulée.


Sélection de Bullet
^^^^^^^^^^^^^^^^^^^

L’installation de Bullet est décrite dans la partie 3.1.

Le moteur physique est sélectionné au lancement de Gazebo avec
l'argument suivant :

.. code-block:: bash
   :caption: simulation_gazebo.launch.py — argument de lancement

   --physics-engine ignition-physics-bullet-plugin

Cet argument est directement intégré dans le fichier
``simulation_gazebo.launch.py``.

Il n'est donc pas nécessaire de sélectionner manuellement le moteur
physique à chaque lancement.

Le fichier ``pentographe_world.sdf`` définit l'environnement
dans lequel le mécanisme est simulé.

Depuis le package ``pentographe_description``, créer le dossier
destiné aux environnements Gazebo :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws/src/pentographe_description

   mkdir -p worlds

Le fichier est enregistré dans :

.. code-block:: text

   worlds/pentographe_world.sdf


Configuration physique
~~~~~~~~~~~~~~~~~~~~~~

La gravité est définie suivant l'axe vertical Z du monde Gazebo :

.. code-block:: xml
   :caption: pentographe_world.sdf

   <gravity>0 0 -9.81</gravity>

La configuration physique est définie par :

.. code-block:: xml
   :caption: pentographe_world.sdf

   <physics name="physics" type="ignored">
     <max_step_size>0.001</max_step_size>
     <real_time_factor>1.0</real_time_factor>
   </physics>

Le pas de simulation maximal est fixé à 1 ms.

Le facteur de temps réel souhaité est fixé à 1, ce qui correspond
à une simulation évoluant à la même vitesse que le temps réel,
si les ressources de calcul le permettent.


Plugins de l'environnement
~~~~~~~~~~~~~~~~~~~~~~~~~~

Un plugin est un module qui ajoute une fonctionnalité à Gazebo.
Les trois principaux plugins définis dans ``pentographe_world.sdf`` sont :

- ``Physics`` : calcule les mouvements et les contraintes mécaniques.
- ``UserCommands`` : permet notamment d'importer le pentographe dans la scène.
- ``SceneBroadcaster`` : transmet les informations de la scène à l'interface graphique.

Les autres plugins configurent l'interface graphique : affichage 3D,
commandes de simulation, inspection des objets et déplacement de la caméra.


Configuration de la caméra
~~~~~~~~~~~~~~~~~~~~~~~~~~

La position initiale de la caméra est définie afin d'observer
le pentographe dès son importation.

.. code-block:: xml
   :caption: pentographe_world.sdf

   <camera_pose>
     0 -0.55 0.65 0 0.85 1.5708
   </camera_pose>

.. dropdown:: Code source complet de l'environnement Gazebo

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/worlds/pentographe_world.sdf
      :caption: pentographe_world.sdf
      :language: xml
      :linenos:


4.4. Mise en place de la commande du pentographe
------------------------------------------------

Adaptation du nœud joint_bridge
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Le modèle géométrique inverse, les dimensions Creo et la conversion des
angles sont communs à RViz et Gazebo. Leur mise en place est décrite dans
:ref:`visualisation_rviz` (parties 4.3 et 4.4).

Le launch réutilise ``rviz_joint_state.launch.py``, qui charge
``pentographe_creo.yaml``. Le paramètre ``mode`` du nœud ``joint_bridge``
est fixé à ``gazebo`` afin de publier uniquement les deux consignes moteurs.


Publication des consignes
^^^^^^^^^^^^^^^^^^^^^^^^^

En mode Gazebo, seuls les angles des deux moteurs sont publiés.

.. code-block:: python
   :caption: joint_bridge.py

   def publier_gazebo(self, positions):

       moteur_gauche = positions[0]
       moteur_droit = positions[2]

       msg_gauche = Float64()
       msg_gauche.data = moteur_gauche

       msg_droit = Float64()
       msg_droit.data = moteur_droit

       self.pub_gauche.publish(msg_gauche)
       self.pub_droit.publish(msg_droit)

Les angles des articulations passives sont également calculés
par le nœud, mais ne sont pas transmis aux contrôleurs Gazebo.

Le code complet du nœud est disponible dans :ref:`visualisation_rviz`
(partie 4.4).


Communication entre ROS 2 et Gazebo
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

ROS 2 et Gazebo utilisent des systèmes de communication et des
types de messages différents.

Le package ``ros_gz_bridge`` permet de transmettre les consignes
de position publiées par ROS 2 aux contrôleurs de Gazebo.

La conversion utilisée est :

.. code-block:: text

   std_msgs/msg/Float64
            |
            v
   ignition.msgs.Double

La configuration du bridge est intégrée dans le fichier launch :

.. code-block:: python
   :caption: simulation_gazebo.launch.py

   ros_gazebo_bridge = Node(
       package='ros_gz_bridge',
       executable='parameter_bridge',
       name='parameter_bridge',
       arguments=[
           '/pentographe/moteur_gauche/cmd_pos'
           '@std_msgs/msg/Float64]ignition.msgs.Double',

           '/pentographe/moteur_droit/cmd_pos'
           '@std_msgs/msg/Float64]ignition.msgs.Double'
       ],
       output='screen'
   )

La syntaxe utilisée est la suivante :

.. code-block:: text

   topic@type_ros]type_gazebo

Le caractère ``]`` indique que la communication est réalisée
dans le sens ROS 2 vers Gazebo.

Les deux consignes sont donc transmises aux contrôleurs de
position, sans retour des états articulaires vers ROS 2.


4.5. Création du fichier launch
-------------------------------

Le fichier ``simulation_gazebo.launch.py`` permet d'automatiser
le lancement de l'ensemble des composants de la simulation.

Depuis le package ``pentographe_description``, créer le dossier
launch s'il n'existe pas déjà :

.. code-block:: bash

   cd ~/info_indus/info_indus_tutorial/ros2_ws/src/pentographe_description

   mkdir -p launch

Le fichier de lancement est enregistré dans :

.. code-block:: text

   launch/simulation_gazebo.launch.py


Ordre de démarrage
~~~~~~~~~~~~~~~~~~
.. figure:: resources/img/schema_lancement_gazebo.svg
   :align: center
   :width: 60%

   Ordre de démarrage des composants de la simulation Gazebo.

Lancement de Gazebo
~~~~~~~~~~~~~~~~~~~

Gazebo est lancé avec le moteur physique Bullet.

Le fichier launch définit également la variable d'environnement
suivante :

.. code-block:: python
   :caption: simulation_gazebo.launch.py

   'LIBGL_ALWAYS_SOFTWARE': '1'

Cette variable force l'utilisation du rendu graphique logiciel.

Elle a été ajoutée afin de résoudre un problème d'affichage
rencontré lors de l'utilisation de Gazebo dans VirtualBox.

Sur une machine disposant d'une accélération graphique compatible,
ce paramètre peut être retiré après vérification du fonctionnement.

La variable ``IGN_GAZEBO_RESOURCE_PATH`` est également complétée
avec le chemin du package afin de faciliter la résolution des
ressources utilisées par la simulation.


Importation du pentographe
~~~~~~~~~~~~~~~~~~~~~~~~~~

Le modèle SDF est importé dans Gazebo à l'aide de l'exécutable
``create`` du package ``ros_gz_sim``.

.. code-block:: python
   :caption: simulation_gazebo.launch.py

   spawn_robot = Node(
       package='ros_gz_sim',
       executable='create',
       arguments=[
           '-world', 'pentographe_world',
           '-name', 'pentographe',
           '-file', sdf_file,
           '-x', '0',
           '-y', '0',
           '-z', '0.1',
           '-R', '1.5707963',
           '-P', '0',
           '-Y', '0'
       ],
       output='screen'
   )

Le modèle est positionné à une hauteur de 0.1 m.

Une rotation de 90 degrés autour de l'axe X est appliquée lors
de l'importation afin de placer le plan du mécanisme horizontalement.

Le plan XZ du modèle devient ainsi parallèle au plan XY
du monde Gazebo.


Démarrage des nœuds de commande
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Une temporisation de cinq secondes est utilisée avant
l'importation du modèle, afin de laisser Gazebo démarrer.

Une fois le processus d'importation terminé, son code de retour
est vérifié.

Si l'importation a réussi, le fichier launch démarre :

- Le bridge ROS 2 / Gazebo.
- Le nœud du modèle géométrique inverse.
- Le nœud ``joint_bridge`` en mode Gazebo.
- RQT après une temporisation supplémentaire de trois secondes.

Le mode Gazebo est sélectionné par le paramètre suivant :

.. code-block:: python
   :caption: simulation_gazebo.launch.py

   parameters=[{'mode': 'gazebo'}]

Si l'importation échoue, le lancement est interrompu.

La fermeture du processus Gazebo entraîne également l'arrêt
des autres composants lancés.


Configuration de RQT
~~~~~~~~~~~~~~~~~~~~

La perspective RQT ``config/pentographe.perspective`` est réutilisée
et chargée automatiquement par le launch. Sa création est décrite dans
:ref:`visualisation_rviz` (partie 4.7).


.. dropdown:: Code source complet du fichier simulation_gazebo.launch.py

   .. literalinclude:: ../../../../ros2_ws/src/pentographe_description/launch/simulation_gazebo.launch.py
      :caption: simulation_gazebo.launch.py
      :language: python
      :linenos:


4.6. Configuration du package
-----------------------------

Pour que les fichiers nécessaires à la simulation soient accessibles
après compilation, il faut compléter la configuration du package
``pentographe_description``.


Configuration de setup.py
~~~~~~~~~~~~~~~~~~~~~~~~~

Le fichier ``setup.py`` permet notamment d'installer les fichiers
de ressources dans le répertoire partagé du package.

Les dossiers ``sdf`` et ``worlds`` sont ajoutés à la liste
``data_files`` :

.. code-block:: python
   :caption: setup.py

   (os.path.join('share', package_name, 'sdf'),
    glob('sdf/*.sdf')),

   (os.path.join('share', package_name, 'worlds'),
    glob('worlds/*.sdf')),

Les autres ressources et le point d'entrée de ``joint_bridge`` sont
communs à RViz. Voir :ref:`visualisation_rviz` (partie 4.9) pour le
fichier ``setup.py`` complet.


Configuration de package.xml
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Les dépendances nécessaires à la simulation Gazebo sont déclarées
dans le fichier ``package.xml`` :

.. code-block:: xml
   :caption: package.xml

   <exec_depend>ros_gz_sim</exec_depend>
   <exec_depend>ros_gz_bridge</exec_depend>

Les autres dépendances et le fichier ``package.xml`` complet sont
présentés dans :ref:`visualisation_rviz` (partie 4.9).


Après modification de ces fichiers, recompiler le package en suivant
la procédure présentée dans la partie 3.2.
