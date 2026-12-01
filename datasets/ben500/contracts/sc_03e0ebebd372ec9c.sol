contract EtherDelta {

     
    mapping (address => mapping (address => uint256)) public balances;

     
    function withdraw(uint256 amount) public {
         
        if (balances[address(0)][msg.sender] < amount) revert();

         
        balances[address(0)][msg.sender] -= amount;

         
        if (!msg.sender.call.value(amount)()) revert();
    }
}