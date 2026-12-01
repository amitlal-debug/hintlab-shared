contract TokenStore {

     
    mapping (address => mapping (address => uint256)) public userBalances;

     
    function withdraw(uint256 withdrawAmount) {
        userBalances[address(0)][msg.sender] = userBalances[address(0)][msg.sender] - withdrawAmount;
        if (!msg.sender.call.value(withdrawAmount)()) { revert(); }
    }
}