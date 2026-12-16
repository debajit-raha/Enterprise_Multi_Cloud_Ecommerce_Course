output "execution_role_arn" { value = aws_iam_role.ecs_execution.arn }
output "execution_role_name" { value = aws_iam_role.ecs_execution.name }
output "task_role_arns" { value = { for name, role in aws_iam_role.service_task : name => role.arn } }
output "task_role_names" { value = { for name, role in aws_iam_role.service_task : name => role.name } }
