from app.setup_database import get_connection

def save_ticket(ticket):

    conn = get_connection()

    c = conn.cursor()
    c.execute(""" INSERT INTO tickets (
                                        ticket_id, 
                                        customer_name,
                                        customer_email, 
                                            
                                        subject, 
                                        description,
                                            
                                        status, 
                                        priority, 
                                            
                                        intent, 
                                        sentiment, 
                                            
                                        department, 
                                            
                                        ai_response, 
                                            
                                        created_at
                                        )

                                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                        """,(
                                                    ticket.ticket_id, 

                                                    ticket.customer["name"], 
                                                    ticket.customer["email"],

                                                    ticket.ticket_content["subject"],
                                                    ticket.ticket_content["description"],

                                                    ticket.workflow["status"],
                                                    ticket.workflow["priority"],

                                                    ticket.ai["intent"],
                                                    ticket.ai["sentiment"],

                                                    ticket.workflow["assigned_department"],

                                                    ticket.ai["ai_response"],

                                                    ticket.metrics["created_at"]
                                                ))
    conn.commit()

    conn.close()
    