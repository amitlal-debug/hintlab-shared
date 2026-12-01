 
pragma solidity ^0.8.0;

contract PaymentProcessor {
    mapping(address => uint256) public payments;

    function processPayment() public payable {
        require(msg.value > 0, "processPayment: ZERO_VALUE");
        payments[msg.sender] += msg.value;
    }

    function refundPayment(uint256 amount) public {
        require(payments[msg.sender] >= amount, "refundPayment: INSUFFICIENT_FUNDS");
        payments[msg.sender] -= amount;
        (bool success, ) = msg.sender.call{value: amount}("");
        if (!success) {
            payments[msg.sender] += amount;  
        }
    }
}