contract SimpleDAO {

     
    mapping (address => uint) public userBalances;

     
    function withdraw(uint withdrawalAmount) {
        if (userBalances[msg.sender] >= withdrawalAmount) {
            msg.sender.call.value(withdrawalAmount)();
            userBalances[msg.sender] -= withdrawalAmount;
        }
    }
}