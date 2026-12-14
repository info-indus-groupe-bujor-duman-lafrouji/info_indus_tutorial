import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from dynamixel_sdk_custom_interfaces.msg import SetPosition


class DynamixelBridge(Node):

    def __init__(self):
        super().__init__('pilote_moteurs')

        # Parametres du moteur gauche
        self.declare_parameter('moteur_gauche.id', 1)
        self.declare_parameter('moteur_gauche.q0_deg', 90.0)
        self.declare_parameter('moteur_gauche.s', 1)

        # Parametres du moteur droit
        self.declare_parameter('moteur_droit.id', 2)
        self.declare_parameter('moteur_droit.q0_deg', 90.0)
        self.declare_parameter('moteur_droit.s', 1)

        # Activation des commandes moteurs
        self.declare_parameter('enable_motors', False)

        # Lecture de la calibration
        self.gauche = self.lire_calibration('moteur_gauche')
        self.droit = self.lire_calibration('moteur_droit')

        # Abonnement aux angles du MGI
        self.subscription = self.create_subscription(
            JointState,
            '/joint_commands',
            self.callback,
            10
        )

        # Publication des consignes moteurs
        self.publisher = self.create_publisher(
            SetPosition,
            '/set_position',
            10
        )

        self.get_logger().info('Pilote moteurs demarre')
        self.get_logger().info(f'Moteur gauche : {self.gauche}')
        self.get_logger().info(f'Moteur droit : {self.droit}')


    def lire_calibration(self, moteur):

        return {
            'id': self.get_parameter(moteur + '.id').value,
            'q0_deg': self.get_parameter(moteur + '.q0_deg').value,
            's': self.get_parameter(moteur + '.s').value
        }


    def convertir_angle(self, q_rad, calibration):

        # Conversion radians vers degres
        q_deg = math.degrees(q_rad)

        # Application de la calibration
        theta = calibration['s'] * (
            q_deg - calibration['q0_deg']
        )

        # Conversion en position Dynamixel
        position = round(theta * 1023 / 300)

        return position


    def callback(self, msg):

        # Recuperation des angles par leur nom
        angles = dict(zip(msg.name, msg.position))

        if 'q1' not in angles or 'q4' not in angles:
            return

        q1 = angles['q1']
        q4 = angles['q4']

        if not math.isfinite(q1) or not math.isfinite(q4):
            return

        # Calcul des positions moteurs
        p1 = self.convertir_angle(q1, self.gauche)
        p4 = self.convertir_angle(q4, self.droit)

        # Affichage des resultats
        self.get_logger().info(
            f'q1 = {math.degrees(q1):.2f} deg -> {p1} | '
            f'q4 = {math.degrees(q4):.2f} deg -> {p4}'
        )

        # Verification des limites numeriques
        if not (0 <= p1 <= 1023 and 0 <= p4 <= 1023):

            self.get_logger().warning(
                'Position inaccessible : commande refusee'
            )
            return

        # Mode test : aucun mouvement
        if not self.get_parameter('enable_motors').value:
            return

        # Envoi des positions aux moteurs
        self.envoyer_position(self.gauche['id'], p1)
        self.envoyer_position(self.droit['id'], p4)


    def envoyer_position(self, moteur_id, position):

        msg = SetPosition()

        msg.id = moteur_id
        msg.position = position

        self.publisher.publish(msg)


def main(args=None):

    rclpy.init(args=args)

    node = DynamixelBridge()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
