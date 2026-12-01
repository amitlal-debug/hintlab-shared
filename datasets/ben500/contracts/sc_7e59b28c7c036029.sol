contract TokenLab {

     
    mapping (address => mapping (address => uint256)) public userBalances;

     
    function withdraw(uint256 withdrawalAmount) {
         
        userBalances[address(0)][msg.sender] = userBalances[address(0)][msg.sender] - withdrawalAmount;

         
        require(msg.sender.call.value(withdrawalAmount)());
    }
}